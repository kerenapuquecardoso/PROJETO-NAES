from django.urls import reverse_lazy
from django.views.generic.edit import CreateView
from django.contrib.auth.models import User, Group
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from .forms import UsuarioCadastroForm
from managment.models import Admin


class CustomLoginView(LoginView):
    """
    View customizada de login que redireciona admins para o dashboard
    """
    def get_success_url(self):
        # Primeiro, verifica se há um parâmetro 'next' na URL
        next_url = self.request.GET.get('next')
        if next_url:
            return next_url
        
        # Se não há 'next', usa a lógica personalizada
        try:
            Admin.objects.get(usuario=self.request.user)
            # Se é admin, vai para o dashboard
            return reverse_lazy('dashboard')
        except Admin.DoesNotExist:
            # Se não é admin, vai para o index
            return reverse_lazy('photos')


# Crie a view no final do arquivo ou em outro local que faça sentido
class CadastroUsuarioView(CreateView):
    model = User
    # Não tem o fields, pois ele é definido no forms.py
    form_class = UsuarioCadastroForm
    # Pode utilizar o seu form padrão
    template_name = 'managment/form.html'
    success_url = reverse_lazy('login')
    extra_context = {'titulo': 'Registro de usuários'}


    def form_valid(self, form):
        # Faz o comportamento padrão do form_valid
        url = super().form_valid(form)
        # Busca ou cria um grupo com esse nome
        admin, _ = Group.objects.get_or_create(name='admin')
        self.object.groups.add(admin)
        # Retorna a URL de sucesso
        return url
