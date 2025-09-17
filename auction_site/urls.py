"""
URL configuration for auction_site project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from home_page.views import index1,management,login_view,register_view,set_purse,add_team,delete_team,team_management,player_management,auction,management_base,player_list,teamlist,base,playerlist,logout_view
urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('', index1, name='index'),
    path('team_management/', team_management, name='team_management'), 
    path('set_purse/', set_purse, name='set_purse'),
    path('add_team/', add_team, name='add_team'),
    path('delete_team/', delete_team, name='delete_team'),
    path('player_management/', player_management, name='player'),
    path('auction/', auction, name='auction'),
    path('management_base/', management_base, name='management_base'),
    path('base/', base, name='base'),
    path('player_list/', player_list, name='player_list'),
    path('playerlist/', playerlist, name='playerlist'),
    path('logout/', logout_view, name='logout'), 
    

    path('<str:name>/', teamlist, name='teamlist'),
]