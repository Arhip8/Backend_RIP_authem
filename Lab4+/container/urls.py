from django.urls import path
from .views import *

urlpatterns = [
    # Набор методов для услуг
    path('api/containers/', search_containers),  # GET
    path('api/containers/<int:container_id>/', get_container_by_id),  # GET
    path('api/containers/<int:container_id>/update/', update_container),  # PUT
    path('api/containers/<int:container_id>/update_image/', update_container_image),  # POST
    path('api/containers/<int:container_id>/delete/', delete_container),  # DELETE
    path('api/containers/create/', create_container),  # POST
    path('api/containers/<int:container_id>/add_to_transportation/', add_container_to_transportation),  # POST
]
