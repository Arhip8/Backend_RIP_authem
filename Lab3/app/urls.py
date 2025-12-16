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
 
    # Набор методов для заявок
    path('api/transportations/', search_transportations),  # GET
    path('api/transportations/<int:transportation_id>/', get_transportation_by_id),  # GET
    path('api/transportations/<int:transportation_id>/update/', update_transportation),  # PUT
    path('api/transportations/<int:transportation_id>/update_status_user/', update_status_user),  # PUT
    path('api/transportations/<int:transportation_id>/update_status_admin/', update_status_admin),  # PUT
    path('api/transportations/<int:transportation_id>/delete/', delete_transportation),  # DELETE
 
    # Набор методов для м-м
    path('api/transportations/<int:transportation_id>/update_container/<int:container_id>/', update_container_in_transportation),  # PUT
    path('api/transportations/<int:transportation_id>/delete_container/<int:container_id>/', delete_container_from_transportation),  # DELETE
 
    # Набор методов пользователей
    path('api/users/register/', register), # POST
    path('api/users/login/', login), # POST
    path('api/users/logout/', logout), # POST
    path('api/users/<int:user_id>/update/', update_user) # PUT
]