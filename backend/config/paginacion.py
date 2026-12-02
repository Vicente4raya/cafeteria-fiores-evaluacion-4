from rest_framework.pagination import PageNumberPagination


class Paginacion(PageNumberPagination):
    """10 elementos por página (RF-01). El front puede pedir ?page_size=N (máx. 100) para listas de selección."""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100
