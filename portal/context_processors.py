from .models import Polygon

def polygons(request):
    """
    Контекстный процессор для добавления полигонов во все шаблоны
    """
    return {
        'polygons': Polygon.objects.filter(is_active=True)
    }