from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from managment.models import Admin


class Command(BaseCommand):
    help = 'Cria um novo usuário admin'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Nome de usuário')
        parser.add_argument('email', type=str, help='Email do usuário')
        parser.add_argument('password', type=str, help='Senha do usuário')
        parser.add_argument('name', type=str, help='Nome completo do admin')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']
        name = options['name']

        # Verifica se o usuário já existe
        if User.objects.filter(username=username).exists():
            self.stdout.write(
                self.style.ERROR(f'Usuário "{username}" já existe!')
            )
            return

        # Cria o usuário
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # Cria o admin associado
        admin = Admin.objects.create(
            usuario=user,
            name=name
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Admin "{name}" criado com sucesso!\n'
                f'Username: {username}\n'
                f'Email: {email}'
            )
        )
