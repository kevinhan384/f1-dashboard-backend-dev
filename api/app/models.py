from django.db import models

class DriverComparison(models.Model):
    # Store driver abbreviations (e.g., 'HAM', 'VER')
    driver_1 = models.CharField(max_length=10)
    driver_2 = models.CharField(max_length=10)
    count = models.PositiveIntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        # Ensure only one record exists per pair
        unique_together = ('driver_1', 'driver_2')
        indexes = [
            models.Index(fields=['-count']),  # Index for fast ordering by popularity
        ]

    def save(self, *args, **kwargs):
        # Enforce alphabetical order automatically
        if self.driver_1 > self.driver_2:
            self.driver_1, self.driver_2 = self.driver_2, self.driver_1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.driver_1} vs {self.driver_2}: {self.count}"