from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.urls import reverse  
import datetime

class LeaveRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    employee = models.ForeignKey(User, on_delete=models.CASCADE)
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(default=timezone.now)
    reason = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.username} - {self.status}"

    def get_absolute_url(self):
        # Redirect to leave list page after create/update
        return reverse('leave-list')

    def leave_days_excluding_weekends(self):
        day_count = 0
        current_day = self.start_date
        while current_day <= self.end_date:
            if current_day.weekday() < 5:  # 0=Mon to 4=Fri are counted
                day_count += 1
            current_day += datetime.timedelta(days=1)
        return day_count