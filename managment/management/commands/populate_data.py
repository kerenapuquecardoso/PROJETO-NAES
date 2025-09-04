from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from managment.models import Admin, Category, Client, Clothing, ClothingImages
from decimal import Decimal
import random


class Command(BaseCommand):
    help = 'Popula o banco de dados com dados de exemplo para demonstrar QuerySets'

    def handle(self, *args, **options):
        self.stdout.write('Criando dados de exemplo...')

        # Criar usuários e admins de exemplo
        admins_data = [
            {'username': 'admin1', 'email': 'admin1@teste.com', 'name': 'Maria Silva'},
            {'username': 'admin2', 'email': 'admin2@teste.com', 'name': 'João Santos'},
            {'username': 'admin3', 'email': 'admin3@teste.com', 'name': 'Ana Costa'},
        ]

        admins = []
        for admin_data in admins_data:
            user, created = User.objects.get_or_create(
                username=admin_data['username'],
                defaults={
                    'email': admin_data['email'],
                    'is_staff': True
                }
            )
            if created:
                user.set_password('admin123')
                user.save()
                self.stdout.write(f'Usuário {admin_data["username"]} criado')

            admin, created = Admin.objects.get_or_create(
                usuario=user,
                defaults={'name': admin_data['name']}
            )
            if created:
                self.stdout.write(f'Admin {admin_data["name"]} criado')
            admins.append(admin)

        # Criar clientes de exemplo
        clients_data = [
            {'username': 'cliente1', 'email': 'cliente1@teste.com', 'name': 'Carla Oliveira', 'phone': '11999999001'},
            {'username': 'cliente2', 'email': 'cliente2@teste.com', 'name': 'Paulo Ferreira', 'phone': '11999999002'},
            {'username': 'cliente3', 'email': 'cliente3@teste.com', 'name': 'Lucia Almeida', 'phone': '11999999003'},
        ]

        for client_data in clients_data:
            user, created = User.objects.get_or_create(
                username=client_data['username'],
                defaults={'email': client_data['email']}
            )
            if created:
                user.set_password('cliente123')
                user.save()

            client, created = Client.objects.get_or_create(
                usuario=user,
                defaults={
                    'name': client_data['name'],
                    'phone': client_data['phone']
                }
            )
            if created:
                self.stdout.write(f'Cliente {client_data["name"]} criado')

        # Criar categorias de exemplo
        categorias_data = [
            'Vestidos de Noiva',
            'Vestidos de Festa',
            'Vestidos Casuais',
            'Acessórios',
            'Sapatos',
            'Bolsas',
            'Joias',
        ]

        categorias = []
        for i, categoria_name in enumerate(categorias_data):
            admin = admins[i % len(admins)]  # Distribui entre os admins
            categoria, created = Category.objects.get_or_create(
                name=categoria_name,
                defaults={'admin': admin}
            )
            if created:
                self.stdout.write(f'Categoria {categoria_name} criada por {admin.name}')
            categorias.append(categoria)

        # Criar roupas de exemplo
        roupas_data = [
            {'name': 'Vestido de Noiva Clássico', 'description': 'Elegante vestido com cauda longa', 'size': 'M', 'color': 'Branco', 'value': '2500.00'},
            {'name': 'Vestido de Noiva Moderno', 'description': 'Design contemporâneo e sofisticado', 'size': 'P', 'color': 'Off-White', 'value': '3200.00'},
            {'name': 'Vestido de Festa Azul', 'description': 'Perfeito para casamentos e eventos', 'size': 'G', 'color': 'Azul', 'value': '850.00'},
            {'name': 'Vestido Casual Floral', 'description': 'Confortável para o dia a dia', 'size': 'M', 'color': 'Multicolor', 'value': '320.00'},
            {'name': 'Vestido de Festa Vermelho', 'description': 'Elegante para ocasiões especiais', 'size': 'P', 'color': 'Vermelho', 'value': '750.00'},
            {'name': 'Vestido Longo Preto', 'description': 'Clássico e atemporal', 'size': 'G', 'color': 'Preto', 'value': '680.00'},
            {'name': 'Vestido de Noiva Vintage', 'description': 'Inspiração retro com detalhes únicos', 'size': 'M', 'color': 'Champagne', 'value': '2800.00'},
            {'name': 'Vestido Casual Verde', 'description': 'Estilo boho chic', 'size': 'P', 'color': 'Verde', 'value': '420.00'},
            {'name': 'Vestido de Festa Dourado', 'description': 'Brilho e sofisticação', 'size': 'M', 'color': 'Dourado', 'value': '950.00'},
            {'name': 'Vestido Midi Rosa', 'description': 'Feminino e delicado', 'size': 'G', 'color': 'Rosa', 'value': '480.00'},
        ]

        for i, roupa_data in enumerate(roupas_data):
            # Distribui entre categorias apropriadas
            if 'Noiva' in roupa_data['name']:
                categoria = next(c for c in categorias if 'Noiva' in c.name)
            elif 'Festa' in roupa_data['name']:
                categoria = next(c for c in categorias if 'Festa' in c.name)
            else:
                categoria = next(c for c in categorias if 'Casuais' in c.name)
            
            admin = admins[i % len(admins)]  # Distribui entre os admins
            
            roupa, created = Clothing.objects.get_or_create(
                name=roupa_data['name'],
                defaults={
                    'description': roupa_data['description'],
                    'size': roupa_data['size'],
                    'color': roupa_data['color'],
                    'value': Decimal(roupa_data['value']),
                    'category': categoria,
                    'admin': admin
                }
            )
            if created:
                self.stdout.write(f'Roupa {roupa_data["name"]} criada por {admin.name}')
                
                # Criar imagem de exemplo para a roupa
                ClothingImages.objects.get_or_create(
                    clothing=roupa,
                    defaults={
                        'image_url': 'https://cdn3.iconfinder.com/data/icons/fashion-16/1000/fashion_dress-1024.png'
                    }
                )

        self.stdout.write(
            self.style.SUCCESS('Dados de exemplo criados com sucesso!')
        )
        self.stdout.write(
            f'Criados: {Admin.objects.count()} admins, '
            f'{Client.objects.count()} clientes, '
            f'{Category.objects.count()} categorias, '
            f'{Clothing.objects.count()} roupas'
        )
