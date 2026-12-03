import json
import logging
import requests
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import CarMake, CarModel
from .populate import initiate
from .restapis import analyze_review_sentiments, get_request, post_review

# Get an instance of a logger
logger = logging.getLogger(__name__)


# Handle sign in requests
@csrf_exempt
def login_user(request):
    data = json.loads(request.body)
    username = data['userName']
    password = data['password']
    user = authenticate(username=username, password=password)
    data = {"userName": username}
    if user is not None:
        login(request, user)
        data = {"userName": username, "status": "Authenticated"}
    return JsonResponse(data)


# Handle sign out requests
def logout_request(request):
    logout(request)
    return JsonResponse({"userName": ""})


# Handle sign up requests
@csrf_exempt
def registration(request):
    data = json.loads(request.body)
    username = data['userName']
    if User.objects.filter(username=username).exists():
        return JsonResponse(
            {"userName": username, "error": "Already Registered"})
    user = User.objects.create_user(
        username=username,
        password=data['password'],
        first_name=data['firstName'],
        last_name=data['lastName'],
        email=data['email'])
    login(request, user)
    return JsonResponse({"userName": username, "status": "Authenticated"})


# List all car makes and models
def get_cars(request):
    if not CarMake.objects.exists():
        initiate()
    car_models = CarModel.objects.select_related('car_make')
    cars = [{"CarModel": car.name, "CarMake": car.car_make.name}
            for car in car_models]
    return JsonResponse({"CarModels": cars})


# List all dealers, or only the dealers in one state
def get_dealerships(request, state="All"):
    endpoint = "/fetchDealers"
    if state != "All":
        endpoint += "/" + state
    dealers = get_request(endpoint)
    if dealers is None:
        return JsonResponse({"status": 500, "message": "Service error"})
    return JsonResponse({"status": 200, "dealers": dealers})


# List the reviews of one dealer with the sentiment of each review
def get_dealer_reviews(request, dealer_id):
    reviews = get_request(f"/fetchReviews/dealer/{dealer_id}")
    if reviews is None:
        return JsonResponse({"status": 500, "message": "Service error"})
    for review in reviews:
        result = analyze_review_sentiments(review['review']) or {}
        review['sentiment'] = result.get('sentiment', 'neutral')
    return JsonResponse({"status": 200, "reviews": reviews})


# Show the details of one dealer
def get_dealer_details(request, dealer_id):
    dealer = get_request(f"/fetchDealer/{dealer_id}")
    if dealer is None:
        return JsonResponse({"status": 500, "message": "Service error"})
    return JsonResponse({"status": 200, "dealer": dealer})


# Save a review from a signed in user
@csrf_exempt
def add_review(request):
    if request.user.is_anonymous:
        return JsonResponse({"status": 403, "message": "Unauthorized"})
    try:
        post_review(json.loads(request.body))
    except (requests.RequestException, ValueError) as err:
        logger.error("Could not post the review: %s", err)
        return JsonResponse(
            {"status": 500, "message": "Error in posting review"})
    return JsonResponse({"status": 200})
