from django.urls import path

from . import views


urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("create/", views.create_strategy, name="create_strategy"),
    path("execute/<int:strategy_id>/", views.execute_strategy, name="execute_strategy"),
]


