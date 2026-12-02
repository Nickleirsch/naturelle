from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from articles.models import Article
from articles.services.article_manager import ArticleManager

@login_required
# Render articles
def browse_articles(request):
    articles = Article.objects.filter(public=True).order_by('-date_published')
    return render(request, 'browse_articles.html', {'articles': articles})

@staff_member_required
# Manage articles (add, edit, delete, toggle visibility)
def manage_articles(request):
    query = request.GET.get('q', '')

    if request.method == 'POST':
        action = request.POST.get('action')
        form_data = request.POST

        if action == 'add':
            ArticleManager.add_article(form_data)
        elif action == 'edit':
            ArticleManager.edit_article(form_data)
        elif action == 'delete':
            ArticleManager.delete_article(form_data.get('article_id'))
        elif action == 'toggle':
            ArticleManager.toggle_article_visibility(form_data.get('article_id'))

        return redirect('articles:manage_articles')

    # GET: Fetch articles
    articles = ArticleManager.get_articles(query)

    return render(request, 'admin/manage_articles.html', {
        'articles': articles,
        'query': query,
    })


@login_required
def track_article_click(request, article_id):
    # Track article click and award bonus points
    response = ArticleManager.track_click_and_award_bonus(request.user, article_id)
    return JsonResponse(response)