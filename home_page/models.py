from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class base_purse(models.Model):
    base_purse=models.IntegerField(default=0)
class Team(models.Model):
    Team_name=models.CharField(max_length=100)
    purse_left=models.IntegerField(null=True)
class auction_set(models.Model):
    set_id=models.IntegerField()
    base_price=models.IntegerField()
class Players(models.Model):
    name=models.CharField(max_length=100)
    amount=models.IntegerField(null=True)
    team=models.ForeignKey(Team,on_delete=models.SET_NULL,null=True)
    set_id=models.ForeignKey(auction_set,on_delete=models.SET_NULL,null=True)
    chess_id=models.CharField(max_length=100)

