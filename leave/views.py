from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.shortcuts import redirect
from .models import LeaveRequest
from .forms import LeaveRequestForm
from django.db import models

# ✅ List view for all leaves based on user role
  

class LeaveListView(LoginRequiredMixin, ListView):
    model = LeaveRequest
    template_name = 'leave/leave_list.html'
    context_object_name = 'leaves'

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return LeaveRequest.objects.all()
        elif user.is_staff:
            return LeaveRequest.objects.filter(
                models.Q(employee__is_staff=False, employee__is_superuser=False) |
                models.Q(employee=user)
            )
        else:
            return LeaveRequest.objects.filter(employee=user)



# ✅ Create view — Only employees can create
class LeaveCreateView(LoginRequiredMixin, CreateView):
    model = LeaveRequest
    form_class = LeaveRequestForm
    template_name = 'leave/leave_form.html'
    
    def form_valid(self, form):
        form.instance.employee = self.request.user
        return super().form_valid(form)


# ✅ Detail view — Only creator, staff, or superuser can view
class LeaveDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = LeaveRequest
    template_name = 'leave/leave_detail.html'

    def test_func(self):
        obj = self.get_object()
        user = self.request.user
        return user == obj.employee or user.is_staff or user.is_superuser

# ✅ Update view — Only creator or privileged users
class LeaveUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = LeaveRequest
    form_class = LeaveRequestForm
    template_name = 'leave/leave_form.html'

    def test_func(self):
        leave = self.get_object()
        user = self.request.user
        return user == leave.employee or user.is_staff or user.is_superuser

# ✅ Status update view — Only HR or superuser can change status
class LeaveStatusUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = LeaveRequest
    fields = ['status']
    template_name = 'leave/leave_status_form.html'  # you can create a minimal template or skip it

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if 'status' in request.POST:
            new_status = request.POST.get('status')
            if new_status in dict(LeaveRequest.STATUS_CHOICES).keys():
                self.object.status = new_status
                self.object.save()
        return redirect('leave-list')

# ✅ Delete view — Creator or superuser can delete
class LeaveDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = LeaveRequest
    success_url = '/leaves/'
    template_name = 'leave/leave_confirm_delete.html'

    def test_func(self):
        obj = self.get_object()
        user = self.request.user
        return user == obj.employee or user.is_superuser
