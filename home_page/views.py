from django.shortcuts import render,redirect
from django.http import HttpResponse
from .models import *
from django.contrib.auth.models import User
import random
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
import requests
# Create your views here.
def login_view(request):
   Storage=messages.get_messages(request)
   Storage.used=True
   if request.method =="POST":
      user_name=request.POST.get('username')
      password=request.POST.get('pass')
      user=User.objects.filter(username=user_name)
      if not user.exists():
         messages.error(request, "Username not found")
         return redirect('/login/')
      user=authenticate(username=user_name,password=password)
      if not user:
         messages.error(request,"incorrect password")
         return redirect('/login/')
      login(request,user)
      if not user.is_staff:
         return redirect('/')
      else:
         return redirect('/auction/')
   return render(request,'login.html')
def logout_view(request):
   logout(request)
   return redirect('/login/')
def register_view(request):
   storage = messages.get_messages(request)
   storage.used = True
   if request.method=="POST":
      fname=request.POST.get('fname')
      lname=request.POST.get('lname')
      username=request.POST.get('username')
      confirm=request.POST.get('pass1')
      password=request.POST.get('pass')
      if User.objects.filter(username=username).exists():
         messages.error(request,"username already exists")
         return redirect('/register/')  
      if confirm==password:
         user=User.objects.create(first_name=fname,last_name=lname,username=username)
         user.set_password(password)
         user.save()
         messages.success(request, "Account created") 
         return redirect('/login/')
      else:
         messages.error(request,"password and confirm password not same")
         return redirect('/register/')
   return render(request,'register.html')
@login_required(login_url="/login/")
def team_management(request):
   storage=messages.get_messages(request)
   storage.used=True
   if request.method=="POST":
      form_type=request.POST.get('form_type')
      if form_type=="add_set":
         set_id=request.POST.get('sets_no')
         base=request.POST.get('set_price')
         if  auction_set.objects.filter(set_id=set_id):
            messages.error(request,"Slot alredy exists")
            return redirect('/team_management/')
         else:
            auction_set.objects.create(set_id=set_id,base_price=base)
            messages.success(request,"Slot created")
            return redirect('/team_management/')
      elif form_type=="del_set":
         set_id=request.POST.get("set_del")
         slot=auction_set.objects.filter(set_id=set_id)
         if not slot.exists():
            messages.error(request,"Slot does not exists")
            return redirect('/team_management/')
         else:
            slot.delete()
            messages.success(request,"slot deleted")
   team_list = Team.objects.values_list('Team_name', flat=True)
   context={
      "team_list":team_list
   }
   return render(request,'team_management.html',context)
@login_required(login_url="/login/") 
def set_purse(request):
   storage=messages.get_messages(request)
   storage.used=True
   if request.method=="POST":
      purse=request.POST.get('purse')
      first=base_purse.objects.first()
      if first is None:
         base_purse.objects.create(base_purse=purse)
         messages.success(request,"Purse Saved")
      else:
         first.base_purse=purse
         teams=Team.objects.all()
         for team in teams:
            team.purse_left=purse
            team.save()
         first.save()
         messages.success(request,"Purse edited")
      return redirect('/team_management/')
   return render(request,'team_management.html')
@login_required(login_url="/login/") 
def add_team(request):
   storage=messages.get_messages(request)
   storage.used=True
   if request.method=="POST":
      team=request.POST.get('team_name')
      if  Team.objects.filter(Team_name=team):
         messages.error(request,"Team already exists")
         return redirect('/team_management/') 
      else:
         initial=base_purse.objects.first()
         if initial is None:
            messages.error(request,"First Set Base Price")
            return redirect('/team_management')
         else:
            Team.objects.create(Team_name=team,purse_left=initial.base_purse)
            messages.success(request,"Team Added")
            return redirect('/team_management/')
   return render(request,'team_management.html')
@login_required(login_url="/login/") 
def delete_team(request):
   storage=messages.get_messages(request)
   storage.used=True
   if request.method=="POST":
      team=request.POST.get('team_del')
      team_del=Team.objects.filter(Team_name=team)
      if not team_del.exists():
         messages.error(request,"Team does not exist")
         return redirect('/team_management/')
      else:
         team_del.delete()
         messages.success(request,"team successfully deleted")
         return redirect('/team_management/')
   return render(request,'team_management.html')
@login_required(login_url="/login/") 
def player_management(request):
   
   storage=messages.get_messages(request)
   storage.used=True
   if request.method=="POST":
      form_type = request.POST.get('form_type')
      if form_type== "add_player":
         player_name=request.POST.get('player_name')
         slot=request.POST.get('player_slot')
         slots=auction_set.objects.filter(set_id=slot).first()
         chess_id=request.POST.get('chess_id')
         url = f"https://lichess.org/api/user/{chess_id}"
         r=requests.get(url,timeout=5)
         if r.status_code==200:
            player=Players.objects.filter(name=player_name)
            if player.exists():
               messages.error(request,"Player Already Exists")
               return redirect('/player_management/')
            else:
               Players.objects.create(name=player_name,set_id=slots,chess_id=chess_id)
               messages.success(request,"player created")
         else:
            messages.error(request,"lichess id is wrong")
         return redirect('/player_management/')
      elif form_type=="del_player":
         player_name=request.POST.get('player_del')
         player=Players.objects.filter(name=player_name)
         if not player.exists():
            messages.error(request,"Player doesnt exists")
            return redirect('/player_management/') 
         else:
            player.delete()
            messages.success(request,"Player Deleted")
            return redirect('/player_management/')
   list_val=auction_set.objects.all()
   team_list = Team.objects.values_list('Team_name', flat=True)
   context={"sets_list":list_val,"team_list":team_list}
   return render(request,'player.html',context)
@login_required(login_url="/login/")
def index1(request):
   Teams=Team.objects.all()
   Team_list=[]
   for team in Teams:
      temp_1=team.Team_name
      temp_2=team.purse_left
      Team_list.append([temp_1,temp_2])
   
   list_val=auction_set.objects.all()
   team_list = Team.objects.values_list('Team_name', flat=True)
   
   if 'current_bid' not in request.session:
      request.session['current_bid'] = 0
   if 'arr' not in request.session:
      request.session['arr'] = []
   if 'set_id' not in request.session:
      request.session['set_id'] = None
   if 'choice' not in request.session:
      request.session['choice'] = None
   if 'val' not in request.session:
      request.session['val'] = ""
   
   last_val = request.session['val']
   current_bid = request.session['current_bid']
   arr = request.session['arr']
   set_id = request.session['set_id']
   choice = request.session['choice']
   
   context = {
      "teams": Team_list,
      "team_list": team_list,
      "sets": list_val,
      "player": choice,
      "current_bid": current_bid,
      "current_team": arr[-1] if arr else "",
      "button": last_val
   }
   
   return render(request, 'dashboard.html', context)
@login_required(login_url="/login/") 
def auction(request):
   Teams=Team.objects.all()
   Team_list=[]
   for team in Teams:
      temp_1=team.Team_name
      temp_2=team.purse_left
      Team_list.append([temp_1,temp_2])
   list_val=auction_set.objects.all()
   if 'current_bid' not in request.session:
      request.session['current_bid']=0
   if 'arr' not in request.session:
        request.session['arr'] = []
   if 'set_id' not in request.session:
        request.session['set_id'] = None
   if 'choice' not in request.session:
        request.session['choice'] = None
   if 'val' not in request.session:
        request.session['val'] =""
   current_bid=request.session['current_bid']
   arr=request.session['arr']
   set_id=request.session['set_id']
   choice=request.session['choice']
   if request.method=="POST":
      val=request.POST.get('button_type')
      request.session['val']=val
      if val =="submit_set":
         set_id=request.POST.get('set')
         if set_id == "choice":
            messages.error(request,"choose a set")
            return redirect('/auction/')
         current_bids=auction_set.objects.filter(set_id=set_id).first()
         if current_bids:
            current_bid=current_bids.base_price
            request.session['current_bid']=current_bid
            request.session['set_id']=set_id
         else:
            messages.error(request,"please select set first")
         return redirect('/auction/')
      if val=="next_player":
         if set_id is not None:
            auction_obj = auction_set.objects.filter(set_id=set_id).first()
            if auction_obj:
               player = Players.objects.filter(set_id=auction_obj, team=None)
               if player:
                  choices=random.choice(player)
                  url = f"https://lichess.org/api/user/{choices.chess_id}"
                  r=requests.get(url,timeout=5)
                  bullet=0
                  blitz=0
                  rapid=0
                  if r.status_code ==200:
                     data=r.json()
                     rating = data.get("perfs", {}).get("bullet", {}).get("rating", None)
                     if rating:
                        bullet=rating
                     rating = data.get("perfs", {}).get("blitz", {}).get("rating", None)
                     if rating:
                        blitz=rating
                     rating = data.get("perfs", {}).get("rapid", {}).get("rating", None)
                     if rating:
                        rapid=rating
                  choice={
                     'player_name':choices.name,
                     'chess_id':choices.chess_id,
                     'bullet':bullet,
                     'rapid':rapid,
                     'blitz':blitz
                  }

                  arr.clear()
                  request.session['choice']=choice
                  request.session['arr'] = []
               else:
                  messages.error(request,"No players exists")
            
         else:
            messages.error(request,"enter a set first")
         return redirect('/auction/')
      current_team=""
      for team in Teams:
         if val==team.Team_name and current_bid!=0:
            current_team=val
            if not arr:
               if(team.purse_left>=current_bid):
                  arr.append(val)
                  request.session['arr']=arr
               else:
                  messages.error(request,"Current Purse too less")
            else:
               if current_bid <10000:
                  current_bid+=1000
               elif current_bid<50000:
                  current_bid+=2000
               elif current_bid<100000:
                  current_bid+=5000
               else:
                  current_bid+=10000
               if(team.purse_left>=current_bid):
                  arr.append(val)
                  request.session['current_bid']=current_bid
                  request.session['arr']=arr
               else:
                  messages.error(request,"Current Purse too less")
            return redirect('/auction/')
      if val=="undo" :
         if arr:
            if current_bid <10000:
               current_bid-=1000
            elif current_bid<50000:
               current_bid-=2000
            elif current_bid<100000:
               current_bid-=5000
            else:
               current_bid-=10000
            arr.pop()
         request.session['arr']=arr
         request.session['current_bid']=current_bid
         return redirect('/auction/')
      elif val=="sold":
         if arr and choice:
            current_team=arr[-1]
            try:
               sol=Team.objects.get(Team_name=current_team)
               player=Players.objects.get(name=choice['player_name'])
               sol.purse_left-=current_bid
               sol.save()
               player.team=sol
               player.amount=current_bid
               player.save()
            except (Team.DoesNotExist, Players.DoesNotExist):
               messages.error(request, "Error in selling player")
         return redirect('/auction/')

      elif val=="undo_sold":
            if choice:
                  try:
                     player = Players.objects.get(name=choice['player_name'])
                     if player.team and player.amount: 
                        team = player.team
                        team.purse_left += player.amount
                        team.save()
                        
                        player.team = None
                        player.amount = None
                        player.save()
                        
                  except Players.DoesNotExist:
                     messages.error(request, "Player not found")
            return redirect('/auction/')
         
      elif val=="reset":
         if set_id:
            auction_obj = auction_set.objects.filter(set_id=set_id).first()
            if auction_obj:
               current_bid = auction_obj.base_price
               request.session['current_bid']=current_bid
         arr.clear()
         request.session['arr']=arr
         request.session['choice'] = None
  
   last_val=request.session['val']
   team_list = Team.objects.values_list('Team_name', flat=True)
   context={"teams":Team_list,"team_list":team_list,"sets":list_val,"player":choice,"current_bid":current_bid,"current_team": arr[-1] if arr else "","button":last_val}
   return render(request,'auction.html',context)
@login_required(login_url="/login/") 
def management(request):
   return render(request,'management.html')
@login_required(login_url="/login/") 
def management_base(request):
   Teams=Team.objects.all()
   team_list=[]
   for team in Teams:
      team_list.append(team.Team_name)
   context={
      "team_list":team_list
   }
   return render(request,'management_base.html',context)
@login_required(login_url="/login/") 
def player_list(request):
   team_list = Team.objects.values_list('Team_name', flat=True)
   player=Players.objects.all()
   player_list=[]
   for players in player:
      player_list.append([players.name,players.team.Team_name,players.amount,players.chess_id])
   context={
      "team_list":team_list,
      "player":player_list
   }
   return render(request, 'player_list.html', context)
@login_required(login_url="/login/") 
def playerlist(request):
   team_list = Team.objects.values_list('Team_name', flat=True)
   player=Players.objects.all()
   player_list=[]
   for players in player:
      player_list.append([players.name,players.team.Team_name,players.amount,players.chess_id])
   context={
      "team_list":team_list,
      "player":player_list
   }
   return render(request,'playerlist.html',context)
@login_required(login_url="/login/") 
def teamlist(request,name):
   team_list = Team.objects.values_list('Team_name', flat=True)
   player=Players.objects.all()
   player_list=[]
   for players in player:
      player_list.append([players.name,players.team.Team_name,players.amount,players.chess_id])
   context={
      "team_list":team_list,
      "player":player_list,
      "team_name":name
   }
   return render(request,'team_list.html',context)
@login_required(login_url="/login/") 
def base(request):
   Teams=Team.objects.all()
   team_list=[]
   for team in Teams:
      team_list.append(team.Team_name)
   context={
      "team_list":team_list
   }
   return render(request,'base.html',context)

   