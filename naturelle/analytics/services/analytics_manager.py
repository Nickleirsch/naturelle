from django.db.models import Sum, Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from django.contrib.auth import get_user_model
from datetime import timedelta
from django.utils.timezone import now
from emissions.models import LoggedEntry

# Import the custom User model
User = get_user_model()

#Singleton class responsible for generating system-wide and per-user carbon emission analytics reports.
class AnalyticsManager:
    _instance = None

    def __new__(cls):
        # Ensures only one instance of AnalyticsManager exists (Singleton pattern).
        if cls._instance is None:
            cls._instance = super(AnalyticsManager, cls).__new__(cls)
        return cls._instance

    def generateSystemReport(self, days=30):
        # Generates a system report of carbon emissions for the last specified days.
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)

        # Count all non-superuser users
        total_users = User.objects.filter(is_superuser=False).count()
        # Sum of all emissions in the system
        total_emissions = LoggedEntry.objects.aggregate(total=Sum('emission'))['total'] or 0

        # Prepare report dictionary
        report_data = {
            'total_users': total_users,
            'total_emissions': round(total_emissions, 2),
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
        }
        # Returns dictionary containing total users, total emissions, and the period range.
        return report_data

    def generate_user_analytics(self, user, days=30):
        # Generates a detailed analytics report for a specific user.
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)

        # Total emissions of this user in the period
        user_emissions = LoggedEntry.objects.filter(user=user, timestamp__range=(start_date, end_date)).aggregate(
            total=Sum('emission'))['total'] or 0

        # All users total and average emission
        all_user_emissions = LoggedEntry.objects.filter(timestamp__range=(start_date, end_date))
        total_emissions = all_user_emissions.aggregate(total=Sum('emission'))['total'] or 1
        total_users = User.objects.filter(is_superuser=False).count()
        avg_emission = total_emissions / total_users if total_users else 0

        # Calculate user's percentile compared to others
        user_totals = all_user_emissions.values('user').annotate(total=Sum('emission')).order_by('total')
        better_than = sum(1 for u in user_totals if u['total'] > user_emissions)
        percentile = int((better_than / len(user_totals)) * 100) if user_totals else 0

        # Previous period (for change calculation)
        prev_start = start_date - timedelta(days=days)
        prev_end = start_date
        prev_total = LoggedEntry.objects.filter(user=user, timestamp__range=(prev_start, prev_end)).aggregate(
            total=Sum('emission'))['total'] or 0
        change = ((prev_total - user_emissions) / prev_total * 100) if prev_total else 0

        # Count distinct days user has logged emissions in the period
        days_logged = (
            LoggedEntry.objects.filter(user=user, timestamp__range=(start_date, end_date))
            .annotate(date=TruncDate('timestamp'))
            .values('date')
            .distinct()
            .count()
        )

        # Retrieve daily emissions (for daily chart)
        daily_emissions_qs = (
            LoggedEntry.objects.filter(user=user, timestamp__range=(start_date, end_date))
            .annotate(date=TruncDate('timestamp'))
            .values('date')
            .annotate(total=Sum('emission'))
            .order_by('date')
        )
        # Convert QuerySet to dictionary {date: total_emission}
        daily_emissions = {entry['date'].strftime('%Y-%m-%d'): round(entry['total'], 2) for entry in daily_emissions_qs}

        # Adjusted to use date ranges correctly
        start_day = start_date.date()
        end_day = end_date.date()

        daily_data = []
        for i in range((end_day - start_day).days + 1):  # ensure inclusive range
            day = start_day + timedelta(days=i)
            day_str = day.strftime('%Y-%m-%d')
            daily_data.append({'date': day_str, 'emission': daily_emissions.get(day_str, 0)})

        # Calculate previous month's total emissions for comparison
        today = now().date()
        first_day_of_this_month = today.replace(day=1)
        last_day_of_last_month = first_day_of_this_month - timedelta(days=1)
        first_day_of_last_month = last_day_of_last_month.replace(day=1)

        previous_month_emissions = LoggedEntry.objects.filter(
            user=user,
            timestamp__date__gte=first_day_of_last_month,
            timestamp__date__lte=last_day_of_last_month
        ).aggregate(total=Sum('emission'))['total'] or 0

        # Returns a dictionary containing various analytics about the user's carbon emissions.
        return {
            'user_emissions': round(user_emissions, 2),
            'average_emissions': round(avg_emission, 2),
            'percentile': percentile,
            'change_percent': round(change, 2),
            'change_percent_abs': round(abs(change), 2),
            'is_increase': change < 0,
            'days_logged': days_logged,
            'average_daily_emission': round(user_emissions / days, 2) if days else 0,
            'days_not_logged': days - days_logged,
            'previous_month_emissions': round(previous_month_emissions, 2),

            # Data for charts
            'emission_insights_pie': {
                'logged_days': days_logged,
                'not_logged_days': days - days_logged
            },
            'daily_emissions_chart': daily_data,
            'user_vs_average_chart': {
                'user_emission': round(user_emissions, 2),
                'average_emission': round(avg_emission, 2)
            }
        }

    def get_daily_active_users(self, days):
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)

        # Query to get daily active users (non-superusers) in the specified date range
        daily_active_users = User.objects.filter(
            last_login__range=(start_date, end_date),
            is_superuser=False
        ).annotate(
            login_date=TruncDate('last_login')
        ).values('login_date').annotate(
            count=Count('id')
        )

        # Convert the QuerySet to a dictionary {date: count}
        date_counts = {item['login_date']: item['count'] for item in daily_active_users}

        # Build data for chart
        labels, counts = [], []
        current_date = start_date.date()
        while current_date <= end_date.date():
            labels.append(current_date.strftime('%Y-%m-%d'))
            counts.append(date_counts.get(current_date, 0))
            current_date += timedelta(days=1)

        # Returns a dictionary containing labels and datasets for daily active users chart.
        return {
            'labels': labels,
            'datasets': [{
                'label': 'Daily Active Users',
                'data': counts,
                'backgroundColor': 'rgba(75, 192, 192, 0.2)',
                'borderColor': 'rgba(75, 192, 192, 1)',
                'borderWidth': 1
            }]
        }

    def get_total_users_data(self, days):
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)

        # Query to get daily user signups (non-superusers) in the specified date range
        user_signups = User.objects.filter(
            date_joined__range=(start_date, end_date),
            is_superuser=False
        ).annotate(
            signup_date=TruncDate('date_joined')
        ).values('signup_date').annotate(
            count=Count('id')
        )

        # Convert the QuerySet to a dictionary {date: count}
        date_counts = {item['signup_date']: item['count'] for item in user_signups}

        running_total = User.objects.filter(
            date_joined__lt=start_date,
            is_superuser=False
        ).count()

        # Build data for chart
        dates, counts, total_counts = [], [], []
        current_date = start_date.date()
        while current_date <= end_date.date():
            daily_count = date_counts.get(current_date, 0)
            dates.append(current_date.strftime('%Y-%m-%d'))
            counts.append(daily_count)
            running_total += daily_count
            total_counts.append(running_total)
            current_date += timedelta(days=1)

        # Returns a dictionary containing labels and datasets for new and total users chart.
        return {
            'labels': dates,
            'datasets': [
                {
                    'label': 'New Users',
                    'data': counts,
                    'backgroundColor': 'rgba(54, 162, 235, 0.2)',
                    'borderColor': 'rgba(54, 162, 235, 1)',
                    'borderWidth': 1,
                    'type': 'bar'
                },
                {
                    'label': 'Total Users',
                    'data': total_counts,
                    'backgroundColor': 'rgba(255, 99, 132, 0.2)',
                    'borderColor': 'rgba(255, 99, 132, 1)',
                    'borderWidth': 2,
                    'type': 'line',
                    'yAxisID': 'y1'
                }
            ]
        }

    def get_carbon_emissions_data(self, days):
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)

        # Query to get daily carbon emissions in the specified date range
        daily_emissions = LoggedEntry.objects.filter(
            timestamp__range=(start_date, end_date)
        ).annotate(
            emission_date=TruncDate('timestamp')
        ).values('emission_date').annotate(
            total=Sum('emission')
        )

        # Convert the QuerySet to a dictionary {date: total_emission}
        date_emissions = {item['emission_date']: item['total'] for item in daily_emissions}

        previous_emissions = LoggedEntry.objects.filter(
            timestamp__lt=start_date
        ).aggregate(total=Sum('emission'))['total'] or 0

        # Prepare data for the chart
        running_total = previous_emissions
        dates, emissions, cumulative_emissions = [], [], []
        current_date = start_date.date()
        while current_date <= end_date.date():
            daily_emission = date_emissions.get(current_date, 0)
            dates.append(current_date.strftime('%Y-%m-%d'))
            emissions.append(round(daily_emission, 2))
            running_total += daily_emission
            cumulative_emissions.append(round(running_total, 2))
            current_date += timedelta(days=1)

        # Returns a dictionary containing labels and datasets for daily and cumulative carbon emissions chart.
        return {
            'labels': dates,
            'datasets': [
                {
                    'label': 'Daily Carbon Emissions (kg CO₂e)',
                    'data': emissions,
                    'backgroundColor': 'rgba(75, 192, 192, 0.2)',
                    'borderColor': 'rgba(75, 192, 192, 1)',
                    'borderWidth': 1,
                    'type': 'bar'
                },
                {
                    'label': 'Total Carbon Emissions (kg CO₂e)',
                    'data': cumulative_emissions,
                    'backgroundColor': 'rgba(153, 102, 255, 0.2)',
                    'borderColor': 'rgba(153, 102, 255, 1)',
                    'borderWidth': 2,
                    'type': 'line',
                    'yAxisID': 'y1'
                }
            ]
        }
