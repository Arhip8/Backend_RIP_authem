from django.urls import path
from .views import *

urlpatterns = [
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
]
