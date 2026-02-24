from django import template

register = template.Library()

@register.filter
def stars(value):
    """Return a string of stars based on integer rating"""
    try:
        return "⭐" * int(value)
    except:
        return ""
