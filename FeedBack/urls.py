
from django.urls import path
from.import views

urlpatterns = [
    path('',views.index,name="home"),
    path('register/',views.reg_view,name="register"),
    path('login/',views.login_view,name="login"),
    path('userdashboard/',views.userdashboard_view,name="userdashboard"),
    path('get_response/', views.get_response, name='get_response'),
    path('admins',views.admins_view,name="admins"),
    path('admindashboard/',views.admindashboard_view,name="admindashboard"),
    path('manageusers/',views.manageusers_view,name="manageusers"),
    path('delete_user/<int:user_id>/', views.delete_user, name="delete_user"), 
    path('feedback/', views.add_feedback, name='add_feedback'),
    path('feedback/list/', views.view_feedbacks, name='view_feedbacks'),
]