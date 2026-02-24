from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

# ---------------------------------------------------
# CUSTOM USER MODEL
# ---------------------------------------------------
class CustomUser(AbstractUser):
    fullname = models.CharField(max_length=100)
    batch_number = models.CharField(max_length=20)

    def __str__(self):
        return self.username


# ---------------------------------------------------
# PG MODEL
# ---------------------------------------------------
class PG(models.Model):

    PG_TYPE_CHOICES = (
        ('boys', 'Boys'),
        ('girls', 'Girls'),
        ('unisex', 'Unisex'),
    )

    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    rating = models.FloatField(default=0)
    description = models.TextField()
    image = models.ImageField(upload_to='pg_images/', blank=True, null=True)
    pg_type = models.CharField(
        max_length=10,
        choices=PG_TYPE_CHOICES,
        default='unisex'
    )

    def __str__(self):
        return self.name


# ---------------------------------------------------
# PG IMAGES MODEL
# ---------------------------------------------------
class PGImage(models.Model):
    pg = models.ForeignKey(PG, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='pg_images/')

    def __str__(self):
        return f"{self.pg.name} Image"


# ---------------------------------------------------
# RESTAURANT MODEL
# ---------------------------------------------------
class Restaurant(models.Model):
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    rating = models.FloatField(default=0)
    description = models.TextField()
    image = models.ImageField(upload_to='restaurant_images/', blank=True, null=True)

    def __str__(self):
        return self.name


# ---------------------------------------------------
# RESTAURANT IMAGES MODEL
# ---------------------------------------------------
class RestaurantImage(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='restaurant_images/')

    def __str__(self):
        return f"{self.restaurant.name} Image"


# ---------------------------------------------------
# REVIEW MODEL
# ---------------------------------------------------
class Review(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    
    pg = models.ForeignKey(PG, on_delete=models.CASCADE, null=True, blank=True)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, null=True, blank=True)
    
    rating = models.IntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        if self.pg:
            return f"Review for PG: {self.pg.name} by {self.user.username}"
        if self.restaurant:
            return f"Review for Restaurant: {self.restaurant.name} by {self.user.username}"
        return "Review"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Update PG rating
        if self.pg:
            reviews = Review.objects.filter(pg=self.pg)
            avg = sum([r.rating for r in reviews]) / reviews.count()
            self.pg.rating = round(avg, 1)
            self.pg.save()

        # Update Restaurant rating
        if self.restaurant:
            reviews = Review.objects.filter(restaurant=self.restaurant)
            avg = sum([r.rating for r in reviews]) / reviews.count()
            self.restaurant.rating = round(avg, 1)
            self.restaurant.save()
