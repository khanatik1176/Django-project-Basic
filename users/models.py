from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):

    role = models.ForeignKey(
        'roles.Role',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )

    is_banned = models.BooleanField(default=False)

    def __str__(self):
        return self.username


