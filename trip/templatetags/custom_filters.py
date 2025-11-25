from django import template
register = template.Library()

@register.filter
def index(list, i):
    try:
        return list[i-1]  # forloop.counter0 相当
    except:
        return ""
