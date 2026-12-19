from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def query_replace(context, parameter, value):
#Сохраняет поиск и фильтры при переходе между страницами
    query = context["request"].GET.copy()
    query[parameter] = value
    return query.urlencode()