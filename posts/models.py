from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

# Create your models here.

# Structured Query Language
# CREATE TABLE expenses (
#    id INTEGER PRIMARY_KEY AUTOINCREMENT,
#    name VARCHAR(100),
#)

class Post(models.Model):
    title = models.CharField(max_length=128) # Strings
    subtitle = models.CharField(max_length=128) # Strings
    body = models.TextField() # Large Sized String
    created_on = models.DateTimeField(auto_now_add=True) # Date and Time: MM / DD / YYYY HH:mm
    author = models.ForeignKey( # Creating a relation to another table
        User,
        on_delete=models.CASCADE
    )
    status = models.ForeignKey(
        "Status",
        on_delete=models.DO_NOTHING
    )

    def __str__(self): # To String -> "Hello World by admin"
        return f"{self.title} by {self.author}"
    
    def get_absolute_url(self):
        # Automatically redirect the user to an specific endpoint when a POST request is sent
        return reverse("post_detail", args=[self.id])
    
class Status(models.Model):
    name = models.CharField(max_length=128, unique=True)
    description = models.CharField(max_length=200, help_text="Write a description about the status")

    def __str__(self):
        return self.name
    
class Comment(models.Model):
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    body = models.TextField()
    created_on = models.DateTimeField(auto_now_add=True)
    posts = models.ManyToManyField(
        # Junction Table: Stores ID's only
        # Many to Many: a comment can be linked to many posts, a post can have many comments
        Post,
        related_name="comments"
    )

    class Meta:
        ordering = ["created_on"]

    def __str__(self):
        return f"Comment by {self.author} on {self.created_on:%Y-%m-%d %H:%M}"