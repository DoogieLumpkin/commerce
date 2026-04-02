from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("create", views.create_listing, name="create_listing"),
    path("listing/<int:listing_id>", views.listing_page, name="listing_page"),
    path("watchlist/<int:listing_id>", views.watchlist, name="watchlist"),
    path("close/<int:listing_id>", views.close_auction, name="close_auction"),
    path("comment/<int:listing_id>", views.add_comment, name="add_comment"),
    path("watchlist_page", views.watchlist_page, name="watchlist_page"),
    path("categories", views.categories, name="categories"),
    path("category/<int:category_id>", views.category_listings, name="category_listings"),
]
