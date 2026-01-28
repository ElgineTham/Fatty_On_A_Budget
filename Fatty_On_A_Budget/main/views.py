from django.shortcuts import render
from django.http import HttpResponse, HttpRequest, HttpResponseRedirect

# Create your views here.
def home(response):
    return render(response, "main/base.html", {"url": "hello"})