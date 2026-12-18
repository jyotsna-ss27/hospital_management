from django import template

register = template.Library()


@register.filter
def get_field(obj, field_name):
    value = getattr(obj, field_name, "")
    return value() if callable(value) else value
