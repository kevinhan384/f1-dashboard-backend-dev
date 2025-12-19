from django.urls import path
from .views import (
    RaceScheduleView, 
    DriverListView, 
    LapPositionView, 
    TelemetryComparisonView,
    PopularComparisonsView
)

urlpatterns = [
    path('selections/', UserSelectionListView.as_view(), name='user-selections'),
    path('races/<int:year>/', RaceScheduleView.as_view(), name='race-schedule'),
    path('drivers/<int:year>/<str:racename>/', DriverListView.as_view(), name='driver-list'),
    path('laps/<int:year>/<str:racename>/<str:driver1>/<str:driver2>/', LapPositionView.as_view(), name='lap-comparison'),
    path('telemetry/<int:year>/<str:racename>/<str:driver1>/<str:driver2>/<int:lap>/', TelemetryComparisonView.as_view(), name='tel-comparison'),
    path('popular/', PopularComparisonsView.as_view(), name='popular-comparisons'),
]