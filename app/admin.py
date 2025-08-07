from django.contrib import admin
from . models import *

admin.site.register(Doctor_Detail)
admin.site.register(Doctor_Register)
admin.site.register(Patient_Detail)
admin.site.register(Report_Detail)
admin.site.register(Send_to_blockchain)