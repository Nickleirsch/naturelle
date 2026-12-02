from django.shortcuts import get_object_or_404
from ..models import Article
from django.utils.dateparse import parse_date

class ArticleManager:
    _instance = None

    def __new__(cls):
        # Ensures only one instance of ArticleManager exists (Singleton pattern).
        if cls._instance is None:
            cls._instance = super(ArticleManager, cls).__new__(cls)
        return cls._instance

    @staticmethod
    def get_articles(query):
        if query:
            return Article.objects.filter(title__icontains=query)
        return Article.objects.all()

    @staticmethod
    def add_article(data):
        article = Article(
            title=data['title'],
            description=data['description'],
            author=data['author'],
            date_published=parse_date(data['date_published']),
            image_url=data['image_url'],
            article_url=data['article_url'],
        )
        article.save()

    @staticmethod
    def edit_article(data):
        article = get_object_or_404(Article, id=data.get('article_id'))
        article.title = data['title']
        article.description = data['description']
        article.author = data['author']
        article.date_published = parse_date(data['date_published'])
        article.image_url = data['image_url']
        article.article_url = data['article_url']
        article.save()

    @staticmethod
    def delete_article(article_id):
        Article.objects.filter(id=article_id).delete()

    @staticmethod
    def toggle_article_visibility(article_id):
        article = get_object_or_404(Article, id=article_id)
        article.public = not article.public
        article.save()

    # Article click tracking and pet bonus award
    @staticmethod
    def track_click_and_award_bonus(user, article_id):
        article = get_object_or_404(Article, id=article_id)

        try:
            from pet.services.observers import PetObserver
            bonus_awarded = PetObserver.on_article_viewed(user)
            if bonus_awarded:
                message = "🎉 Your pet gained +20% emotion for learning! 📚"
            else:
                message = "You already got your pet's learning bonus today! Come back tomorrow."
        except ImportError:
            bonus_awarded = False
            message = "Pet module not found. Please contact support."
        except Exception:
            bonus_awarded = False
            message = "An error occurred while awarding the pet bonus."

        return {
            'success': True,
            'bonus_awarded': bonus_awarded,
            'article': article.title,
            'message': message
        }