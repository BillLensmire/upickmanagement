from django.views.generic import FormView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.conf import settings
from pathlib import Path
from .forms import BlockIPsForm
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import user_passes_test
from django.urls import reverse_lazy
import subprocess
from apps.authentication.models import IpAddressLogging
from django.contrib.auth.decorators import login_required

class BlockIPsManagementView(LoginRequiredMixin, UserPassesTestMixin, FormView):
    """
    View for managing the blockips.conf file.
    Only accessible to superusers.
    """
    template_name = 'servermgr/manage_blockips.html'
    form_class = BlockIPsForm
    success_url = '/servermgr/blockips/'
    
    def test_func(self):
        """Only allow superusers to access this view"""
        return self.request.user.is_superuser
    
    def get(self, request, *args, **kwargs):
        # Check if there's an IP to add to the block list
        ip_to_add = request.GET.get('add_ip')
        if ip_to_add:
            # Define path to blockips.conf
            blockips_path = Path(settings.BASE_DIR) / 'blockips.conf'
        
            # Check if file exists and read content
            if blockips_path.exists():
                with open(blockips_path, 'r') as file:
                    content = file.read()
            else:
                content = '# Add blocked IPs below in format: deny IP_ADDRESS;'
        
            # Add the IP if it's not already in the file
            deny_line = f"deny {ip_to_add};"
            if deny_line not in content:
                if not content.endswith('\n'):
                    content += '\n'
                content += deny_line + '\n'
            
            # Save the updated content
            with open(blockips_path, 'w') as file:
                file.write(content)
            
            messages.success(request, f'IP address {ip_to_add} has been added to the block list.')
        else:
            messages.info(request, f'IP address {ip_to_add} is already in the block list.')
        
        return super().get(request, *args, **kwargs)

    def get_form_kwargs(self):
        """Add initial data to the form"""
        kwargs = super().get_form_kwargs()
        
        # Define path to blockips.conf
        blockips_path = Path(settings.BASE_DIR) / 'blockips.conf'
        
        # Check if file exists
        if blockips_path.exists():
            with open(blockips_path, 'r') as file:
                content = file.read()
            kwargs['initial'] = {'content': content}
        else:
            kwargs['initial'] = {'content': '# Add blocked IPs below in format: deny IP_ADDRESS;'}
        
        return kwargs
    
    def form_valid(self, form):
        """Save the form data to the blockips.conf file"""
        content = form.cleaned_data['content']
        
        # Define path to blockips.conf
        blockips_path = Path(settings.BASE_DIR) / 'blockips.conf'
        
        # Save content to file
        with open(blockips_path, 'w') as file:
            file.write(content)
        
        messages.success(self.request, 'Blocked IPs configuration has been updated successfully.')
        return super().form_valid(form)

@require_POST
@login_required
@user_passes_test(lambda u: u.is_superuser)
def restart_nginx(request):
    """
    View to reload nginx configuration.
    Only accessible to superusers.
    """
    try:
        # Try to reload nginx configuration using nginx -s reload
        # This typically doesn't require root privileges
        result = subprocess.run(['nginx', '-s', 'reload'], 
                               capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            messages.success(request, 'Nginx configuration reloaded successfully.')
            return redirect('servermgr:manage_blockips')
        else:
            # If the direct command fails, try the alternative approach
            messages.warning(request, f'Nginx reload failed: {result.stderr}')
            
            # Provide helpful information to the user
            messages.info(request, 
                'Your changes to the IP blocklist have been saved. However, the automatic reload failed. '
                'To apply changes, please run one of these commands from the terminal: '
                '<br><code>sudo nginx -s reload</code> '
                '<br>or<br><code>sudo systemctl reload nginx</code>')
            return redirect('servermgr:manage_blockips')
            
    except Exception as e:
        messages.error(request, f'An error occurred: {str(e)}')
        messages.info(request, 
            'Your changes to the IP blocklist have been saved. '
            'To apply changes, please run the following command from the terminal: '
            '<code>sudo nginx -s reload</code>')
        return redirect('servermgr:manage_blockips')

class IpAddressLoggingListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """
    View for displaying the IP address logging entries.
    Only accessible to superusers.
    """
    model = IpAddressLogging
    template_name = 'servermgr/ip_logging_list.html'
    context_object_name = 'ip_logs'
    paginate_by = 25
    ordering = ['-timestamp']
    
    def test_func(self):
        """Only allow superusers to access this view"""
        return self.request.user.is_superuser
