from django.shortcuts import render, redirect
from .forms import UserUpdateForm
from django.contrib.auth.decorators import login_required


#@login_required

def profile(request):
    if request.method == 'POST':
        form = UserUpdateForm(request.POST,instance = request.user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = UserUpdateForm(instance = request.user)
    return render(request,'account.html',{'form':form})