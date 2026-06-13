from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import dashboard, login_view, patient_detail, monitor, add_patient

urlpatterns = [
    path('', dashboard, name='dashboard'),
    path('login/', login_view, name='login'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path('patient/add/', add_patient, name='add_patient'),
    # These need the <int:pk> so Django knows to pass the ID to the view
    path('patient/<int:pk>/', patient_detail, name='patient_detail'),
    path('patient/<int:pk>/monitor/', monitor, name='monitor'),
]