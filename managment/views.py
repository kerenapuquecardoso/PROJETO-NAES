from django.shortcuts import render, get_object_or_404
from django.views.generic import TemplateView, CreateView, UpdateView, DeleteView
from django.views.generic.list import ListView
from django.forms import inlineformset_factory
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.utils import timezone
from datetime import timedelta
from managment.models import Admin, Category, Client, Clothing, ClothingImages

class AdminOwnerRequiredMixin(LoginRequiredMixin):
    """
    Mixin que garante que apenas o admin que criou o objeto possa acessá-lo
    """
    def dispatch(self, request, *args, **kwargs):
        # Primeiro verifica se o usuário está logado
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        
        # Verifica se o usuário tem um Admin associado
        try:
            user_admin = Admin.objects.get(usuario=request.user)
        except Admin.DoesNotExist:
            raise PermissionDenied("Você precisa ser um administrador para acessar esta página.")
        
        # Obtém o objeto que está sendo acessado
        obj = self.get_object()
        
        # Verifica se o admin que criou é o mesmo que está tentando acessar
        if obj.admin != user_admin:
            raise PermissionDenied("Você só pode editar/deletar itens que você mesmo criou.")
        
        return super().dispatch(request, *args, **kwargs)
class IndexView(TemplateView):
    template_name = "managment/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Verifica se o usuário está logado e é um admin
        if self.request.user.is_authenticated:
            try:
                user_admin = Admin.objects.get(usuario=self.request.user)
                context['is_admin'] = True
                context['user_admin'] = user_admin
            except Admin.DoesNotExist:
                context['is_admin'] = False
                context['user_admin'] = None
        else:
            context['is_admin'] = False
            context['user_admin'] = None
        
        return context

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "managment/dashboard.html"

    def dispatch(self, request, *args, **kwargs):
        # Verifica se o usuário logado é um admin
        try:
            Admin.objects.get(usuario=request.user)
        except Admin.DoesNotExist:
            raise PermissionDenied("Apenas administradores podem acessar o dashboard.")
        
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Obtém o admin logado
        user_admin = Admin.objects.get(usuario=self.request.user)
        context['user_admin'] = user_admin
        
        # Definir períodos de tempo para filtros
        agora = timezone.now()
        uma_semana_atras = agora - timedelta(days=7)
        um_mes_atras = agora - timedelta(days=30)
        
        # Consultas personalizadas para estatísticas gerais
        context['total_roupas'] = Clothing.objects.count()
        context['total_categorias'] = Category.objects.count()
        context['total_admins'] = Admin.objects.count()
        context['total_clientes'] = Client.objects.count()
        
        # Estatísticas por período temporal
        context['roupas_esta_semana'] = Clothing.objects.filter(created_at__gte=uma_semana_atras).count()
        context['roupas_este_mes'] = Clothing.objects.filter(created_at__gte=um_mes_atras).count()
        context['categorias_esta_semana'] = Category.objects.filter(created_at__gte=uma_semana_atras).count()
        context['categorias_este_mes'] = Category.objects.filter(created_at__gte=um_mes_atras).count()
        
        # Crescimento comparativo (este mês vs mês anterior)
        mes_anterior_inicio = um_mes_atras - timedelta(days=30)
        context['roupas_mes_anterior'] = Clothing.objects.filter(
            created_at__gte=mes_anterior_inicio, 
            created_at__lt=um_mes_atras
        ).count()
        context['categorias_mes_anterior'] = Category.objects.filter(
            created_at__gte=mes_anterior_inicio, 
            created_at__lt=um_mes_atras
        ).count()
        
        # Últimos registros
        context['ultimas_roupas'] = Clothing.objects.select_related('category', 'admin').order_by('-created_at')[:5]
        context['ultimas_categorias'] = Category.objects.select_related('admin').order_by('-created_at')[:3]
        
        # Roupas mais recentemente atualizadas
        context['roupas_atualizadas'] = Clothing.objects.select_related('category', 'admin').order_by('-updated_at')[:3]
        
        # Consultas personalizadas mais complexas
        from django.db.models import Count, Avg, Max, Min
        
        # Categorias com mais roupas
        context['categorias_populares'] = Category.objects.annotate(
            total_roupas=Count('clothing')
        ).filter(total_roupas__gt=0).order_by('-total_roupas')[:5]
        
        # Estatísticas de preços
        price_stats = Clothing.objects.aggregate(
            preco_medio=Avg('value'),
            preco_maximo=Max('value'),
            preco_minimo=Min('value')
        )
        context['estatisticas_precos'] = price_stats
        
        # Admins mais ativos (que mais cadastraram roupas)
        context['admins_ativos'] = Admin.objects.annotate(
            total_roupas=Count('clothing'),
            total_categorias=Count('category')
        ).order_by('-total_roupas')[:5]
        
        # Estatísticas pessoais do admin logado
        context['minhas_roupas_count'] = Clothing.objects.filter(admin=user_admin).count()
        context['minhas_categorias_count'] = Category.objects.filter(admin=user_admin).count()
        context['minhas_ultimas_roupas'] = Clothing.objects.filter(admin=user_admin).order_by('-created_at')[:3]
        
        return context

class AboutView(TemplateView):
    template_name = "managment/about.html"


class PhotosList(ListView):
    template_name = "managment/list/photos/photos.html"
    model = Clothing
    context_object_name = 'clothing_list'
    
    def get_queryset(self):
        # Retorna apenas roupas que têm pelo menos uma imagem
        return Clothing.objects.filter(images__isnull=False).prefetch_related('images').distinct()

class CategoryList(LoginRequiredMixin, ListView):
    template_name = "managment/list/category_list.html"
    model = Category
    context_object_name = 'category_list'
    paginate_by = 10
    extra_context = {
        "titulo": "Lista de Categorias",
        "subTitulo": "Gerencie todas as categorias que você criou",
    }

    def get_queryset(self):
        # Mostra apenas as categorias criadas pelo admin logado
        try:
            user_admin = Admin.objects.get(usuario=self.request.user)
            return Category.objects.filter(admin=user_admin)
        except Admin.DoesNotExist:
            # Se o usuário não é um admin, retorna uma lista vazia
            return Category.objects.none()

class ClothingList(LoginRequiredMixin, ListView):
    template_name = "managment/list/clothing_list.html"
    model = Clothing
    context_object_name = 'clothing_list'
    paginate_by = 10
    extra_context = {
        "titulo": "Lista de Roupas",
        "subTitulo": "Gerencie todas as roupas cadastradas no catálogo",
    }

    def get_queryset(self):
        # Mostra apenas as roupas criadas pelo admin logado
        try:
            user_admin = Admin.objects.get(usuario=self.request.user)
            return Clothing.objects.filter(admin=user_admin)
        except Admin.DoesNotExist:
            # Se o usuário não é um admin, retorna uma lista vazia
            return Clothing.objects.none()

#Create
class AdminCreate(CreateView):
    model = Admin
    fields = ['usuario', 'name']
    template_name = 'managment/form.html'
    success_url = reverse_lazy('index')
    extra_context = {
        "titulo" : "Cadastre-se",
        "subTitulo" : "Seja um admin e obtenha acesso para cadastrar roupas para o catálogo!",
    }        

class ClientCreate(LoginRequiredMixin, CreateView):
    model = Client
    fields = ['usuario', 'name', 'phone']
    template_name = 'managment/form.html'
    success_url = reverse_lazy('index')
    extra_context = {
        "titulo" : "Cadastre-se",
        "subTitulo" : "Seja um cliente para obter acesso exclusivo a promoções!",
    }

ClothingImagesFormSet = inlineformset_factory(
    Clothing, ClothingImages,
    fields=['image_url'],
    extra=1,
    can_delete=True
)

class ClothingCreate(LoginRequiredMixin, CreateView):
    model = Clothing
    fields = ['name', 'description', 'size', 'color', 'value', 'category']
    template_name = 'managment/form2.html'
    success_url = reverse_lazy('index')
    extra_context = {
        "titulo" : "Cadastar Roupa",
        "subTitulo" : "Preencha todos os campos para cadastrar uma nova roupa",
    }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['images_formset'] = ClothingImagesFormSet(self.request.POST)
        else:
            context['images_formset'] = ClothingImagesFormSet()
        return context

    def form_valid(self, form):
        # Automaticamente define o admin logado como o criador
        try:
            user_admin = Admin.objects.get(usuario=self.request.user)
            form.instance.admin = user_admin
        except Admin.DoesNotExist:
            raise PermissionDenied("Você precisa ser um administrador para criar roupas.")
        
        context = self.get_context_data()
        images_formset = context['images_formset']
        self.object = form.save()
        if images_formset.is_valid():
            images_formset.instance = self.object
            images_formset.save()
            return super().form_valid(form)
        else:
            return self.form_invalid(form)

class CategoryCreate(LoginRequiredMixin,CreateView):
    model = Category
    fields = ['name']
    template_name = 'managment/form.html'
    success_url = reverse_lazy('about')
    extra_context = {
        "titulo" : "Cadastrar categoria",
        "subTitulo" : "",
    }

    def form_valid(self, form):
        try:
            user_admin = Admin.objects.get(usuario=self.request.user)
            form.instance.admin = user_admin
        except Admin.DoesNotExist:
            raise PermissionDenied("Você precisa ser um administrador para criar categorias.")
        
        return super().form_valid(form)


class AdminUpdate(LoginRequiredMixin, UpdateView):
    template_name = "managment/form.html"
    model = Admin
    success_url = reverse_lazy("index")
    fields = ['usuario', 'name']
    extra_context = {
        "titulo" : "Atualizar dados do Admin",
        "subTitulo" : "faça isso quando seus dados estiverem desatualizados",
    }
    
    def get_object(self):
        return get_object_or_404(Admin, pk=self.kwargs['pk'], usuario=self.request.user)

class ClientUpdate(LoginRequiredMixin, UpdateView):
    template_name = "managment/form.html"
    model = Client
    success_url = reverse_lazy("index")
    fields = ['usuario', 'name', 'phone']
    extra_context = {
        "titulo" : "Atualizar dados Cliente",
        "subTitulo" : "faça isso quando seus dados estiverem desatualizados",
        
    }

class ClothingUpdate(AdminOwnerRequiredMixin, UpdateView):
    model = Clothing
    fields = ['name', 'description', 'size', 'color', 'value', 'category']
    template_name = 'managment/formUpdateClothing.html'
    success_url = reverse_lazy('photos')
    extra_context = {
        "titulo" : "Atualizar dados Roupa",
        "subTitulo" : "as roupas podem ser atualizadas quando houver mudança de preço, tamanho ou cor",
        
    }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['images_formset'] = ClothingImagesFormSet(self.request.POST, instance=self.object)
        else:
            context['images_formset'] = ClothingImagesFormSet(instance=self.object)
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        images_formset = context['images_formset']
        self.object = form.save()
        if images_formset.is_valid():
            images_formset.instance = self.object
            images_formset.save()
            return super().form_valid(form)
        else:
            return self.form_invalid(form)

class CategoryUpdate(AdminOwnerRequiredMixin, UpdateView):
    template_name = "managment/form.html"
    model = Category
    fields = ['name']
    success_url = reverse_lazy("photos")
    extra_context = {
        "titulo" : "Atualizar a Categoria",
        "subTitulo" : "pode ser atualizado quando houver mudança de nome",
        
    }

#Delete
class AdminDelete(LoginRequiredMixin, DeleteView):
    template_name = "managment/form-excluir.html"
    model = Admin
    success_url = reverse_lazy("photos")
    extra_context = {
        "titulo" : "Deletar Admin",
        "subTitulo" : "Tem certeza que deseja deletar o admin?",
        
    }

class ClientDelete(LoginRequiredMixin, DeleteView):
    template_name = "managment/form-excluir.html"
    model = Client
    success_url = reverse_lazy("photos")
    extra_context = {
        "titulo" : "Deletar Cliente",
        "subTitulo" : "Tem certeza que deseja deletar um cliente?",
        
    }

class ClothingDelete(AdminOwnerRequiredMixin, DeleteView):
    template_name = "managment/form-excluir.html"
    model = Clothing
    success_url = reverse_lazy("photos")
    extra_context = {
        "titulo": "Deletar Roupa",
        "subTitulo": "Tem certeza que deseja deletar esta roupa e todas as imagens associadas?",
    }

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        self.object.images.all().delete()
        return super().delete(request, *args, **kwargs)

class CategoryDelete(AdminOwnerRequiredMixin, DeleteView):
    template_name = "managment/form-excluir.html"
    model = Category
    success_url = reverse_lazy("photos")
    extra_context = {
        "titulo" : "Deletar Categoria",
        "subTitulo" : "Tem certeza que deseja deletar esta categoria?",
    }

