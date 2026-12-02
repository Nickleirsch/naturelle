from django.db import models

class Article(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=1000)
    author = models.CharField(max_length=100)
    date_published = models.DateField()
    image_url = models.URLField(max_length=500)
    article_url = models.URLField(max_length=500)
    public = models.BooleanField(default=True)

    def __str__(self):
        return self.title