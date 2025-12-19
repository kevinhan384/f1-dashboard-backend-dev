import json
import pandas as pd
import fastf1
from fastf1 import plotting

from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .models import UserSelection
from .serializers import UserSelectionSerializer

# Enable FastF1 Cache
fastf1.Cache.enable_cache("app/cache")

# Create your views here.
class UserSelectionListView(APIView):
    """
    Returns the history of race selections for the logged-in user.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Filter to only show the CURRENT user's history
        user_selections = UserSelection.objects.filter(user=request.user).order_by('-created_at')
        serializer = UserSelectionSerializer(user_selections, many=True)
        return Response(serializer.data)

class RaceScheduleView(APIView):
    """
    Get race names for a specific year.
    """
    def get(self, request, year):
        try:
            races = fastf1.get_event_schedule(year)["EventName"].to_json()
            return Response(races, status=status.HTTP_200_OK)
        except Exception as err:
            return Response(str(err), status=status.HTTP_400_BAD_REQUEST)

class DriverListView(APIView):
    """
    Get all drivers for a specific race.
    """
    def get(self, request, year, racename):
        try:
            racedata = fastf1.get_session(year, racename, 'R')
            racedata.load()
            
            drivers = [racedata.get_driver(d).to_json() for d in racedata.drivers]
            return Response(json.dumps(drivers), status=status.HTTP_200_OK)
        except Exception as err:
            return Response(str(err), status=status.HTTP_400_BAD_REQUEST)

class LapPositionView(APIView):
    """
    Compare lap positions between two drivers.
    """
    def get(self, request, year, racename, driver1, driver2):
        try:
            session = fastf1.get_session(year, racename, 'R')
            session.load(telemetry=False, weather=False)
            
            n = session.total_laps
            d1_data = session.laps.pick_driver(driver1)
            d2_data = session.laps.pick_driver(driver2)

            d1_map = dict(zip(d1_data['LapNumber'], d1_data['Position']))
            d2_map = dict(zip(d2_data['LapNumber'], d2_data['Position']))

            posns = []
            for i in range(1, n + 1):
                posns.append({
                    'Lap': i,
                    'driver1Position': d1_map.get(i) if not pd.isna(d1_map.get(i)) else None,
                    'driver2Position': d2_map.get(i) if not pd.isna(d2_map.get(i)) else None
                })

            data = {
                'positions': posns,
                'colorDriver1': plotting.get_driver_color(driver1, session=session),
                'colorDriver2': plotting.get_driver_color(driver2, session=session)
            }

            return Response(data, status=status.HTTP_200_OK)
        except Exception as err:
            return Response(str(err), status=status.HTTP_400_BAD_REQUEST)

class TelemetryComparisonView(APIView):
    """
    Compare telemetry and save selection using the new model fields.
    """
    # permission_classes = [IsAuthenticated]

    def get(self, request, year, racename, driver1, driver2, lap):
        try:
            # 1. Fetch FastF1 Data
            session = fastf1.get_session(year, racename, 'R')
            session.load()

            d1_lap = session.laps.pick_laps(lap).pick_driver(driver1)
            d2_lap = session.laps.pick_laps(lap).pick_driver(driver2)
            
            d1_tel = d1_lap.get_car_data().add_distance()
            d2_tel = d2_lap.get_car_data().add_distance()

            # 2. Process Data for JSON
            d1_speed = d1_tel[['Distance', 'Speed']].rename(columns={"Speed": "speedDriver1"})
            d2_speed = d2_tel[['Distance', 'Speed']].rename(columns={"Speed": "speedDriver2"})
            combined = pd.merge(d1_speed, d2_speed, on='Distance', how='outer').rename(columns={"Distance": "distance"})
            combined = combined.sort_values(by='distance')
            combined_clean = combined.astype(object).where(pd.notnull(combined), None)
            records = combined_clean.to_dict(orient='records')

            # # 3. SAVE SELECTION (Modified for your Model)
            # UserSelection.objects.create(
            #     user=request.user,
            #     year=year,
            #     race=racename,
            #     driver_1=driver1,
            #     driver_2=driver2
            # )

            data = {
                'tel': records,
                'colorDriver1': plotting.get_driver_color(driver1, session=session),
                'colorDriver2': plotting.get_driver_color(driver2, session=session)
            }

            return Response(data, status=status.HTTP_200_OK)

        except Exception as err:
            return Response({"error": str(err)}, status=status.HTTP_400_BAD_REQUEST)
