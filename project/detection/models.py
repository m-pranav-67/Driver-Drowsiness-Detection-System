from django.db import models
from django.contrib.auth.models import User


class DetectionLog(models.Model):
    driver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='detection_logs'   # ✅ useful for queries
    )
    status = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']   # ✅ newest first automatically

    def __str__(self):
        return f"{self.driver.username} - {self.status} - {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"