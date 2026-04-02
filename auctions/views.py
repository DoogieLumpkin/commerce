from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django.http import HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from .models import User, Listing, Category, Bid, Comment

def index(request):
    listings = Listing.objects.filter(is_active=True)
    return render(request, "auctions/index.html", {
        "listings": listings
    })

def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "auctions/login.html")

def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))

def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match."
            })
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken."
            })
    else:
        return render(request, "auctions/register.html")

@login_required
def create_listing(request):
    if request.method == "POST":
        title = request.POST["title"]
        description = request.POST["description"]
        starting_bid = request.POST["starting_bid"]
        image_url = request.POST.get("image_url", "")
        category_id = request.POST.get("category")
        category = Category.objects.get(pk=category_id) if category_id else None

        listing = Listing(
            title=title,
            description=description,
            starting_bid=starting_bid,
            current_price=starting_bid,
            image_url=image_url,
            category=category,
            owner=request.user
        )
        listing.save()
        return HttpResponseRedirect(reverse("listing_page", args=[listing.id]))
    else:
        categories = Category.objects.all()
        return render(request, "auctions/create.html", {
            "categories": categories
        })

def listing_page(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    user = request.user
    is_watchlist = False
    if user.is_authenticated:
        is_watchlist = listing in user.watchlist.all()

    if request.method == "POST":
        if "bid" in request.POST:
            bid_amount = request.POST.get("bid")
            try:
                bid_amount = float(bid_amount)
                min_bid = listing.starting_bid if listing.current_price == 0 else listing.current_price
                if bid_amount >= min_bid and (listing.current_price == 0 or bid_amount > listing.current_price):
                    bid = Bid(listing=listing, bidder=user, amount=bid_amount)
                    bid.save()
                    listing.current_price = bid_amount
                    listing.save()
                    messages.success(request, "Bid placed successfully!")
                else:
                    messages.error(request, f"Bid must be at least ${min_bid:.2f} and greater than current price.")
            except ValueError:
                messages.error(request, "Invalid bid amount.")
            return HttpResponseRedirect(reverse("listing_page", args=[listing.id]))

    bids = listing.bids.all()[:10]
    return render(request, "auctions/listing.html", {
        "listing": listing,
        "bids": bids,
        "is_watchlist": is_watchlist
    })

@login_required
def watchlist(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    user = request.user
    if request.method == "POST":
        if "watchlist" in request.POST:
            action = request.POST.get("watchlist")
            if action == "add":
                user.watchlist.add(listing)
            elif action == "remove":
                user.watchlist.remove(listing)
    return HttpResponseRedirect(reverse("listing_page", args=[listing.id]))

@login_required
def close_auction(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    if request.user == listing.owner and listing.is_active:
        listing.is_active = False
        highest_bid = listing.bids.order_by('-amount').first()
        if highest_bid:
            listing.winner = highest_bid.bidder
        listing.save()
    return HttpResponseRedirect(reverse("listing_page", args=[listing.id]))

@login_required
def add_comment(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    if request.method == "POST":
        comment_text = request.POST.get("comment")
        if comment_text:
            comment = Comment(listing=listing, author=request.user, text=comment_text)
            comment.save()
    return HttpResponseRedirect(reverse("listing_page", args=[listing.id]))

@login_required
def watchlist_page(request):
    user = request.user
    listings = user.watchlist.all()
    return render(request, "auctions/watchlist.html", {
        "listings": listings
    })

def categories(request):
    all_categories = Category.objects.all()
    return render(request, "auctions/categories.html", {
        "categories": all_categories
    })

def category_listings(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    listings = Listing.objects.filter(category=category, is_active=True)
    return render(request, "auctions/category_listings.html", {
        "category": category,
        "listings": listings
    })
def categories(request):
    all_categories = Category.objects.all()
    return render(request, "auctions/categories.html", {
        "categories": all_categories
    })

def category_listings(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    listings = Listing.objects.filter(category=category, is_active=True)
    return render(request, "auctions/category_listings.html", {
        "category": category,
        "listings": listings
    })
