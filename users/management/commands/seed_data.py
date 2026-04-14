from django.core.management.base import BaseCommand
from users.models import Role, BusinessElement, AccessRule, User


class Command(BaseCommand):
    help = 'Заполнение БД тестовыми данными'

    def handle(self, *args, **options):
        self.stdout.write('Создаем роли...')
        roles_data = [
            {'name': 'Администратор', 'code': 'admin', 'description': 'Полный доступ', 'is_admin': True},
            {'name': 'Менеджер', 'code': 'manager', 'description': 'Управление заказами', 'is_admin': False},
            {'name': 'Пользователь', 'code': 'user', 'description': 'Обычный пользователь', 'is_admin': False},
            {'name': 'Гость', 'code': 'guest', 'description': 'Только чтение', 'is_admin': False},
        ]
        roles = {}
        for rd in roles_data:
            role, _ = Role.objects.update_or_create(code=rd['code'], defaults=rd)
            roles[rd['code']] = role

        self.stdout.write('Создаем бизнес-элементы...')
        elements_data = [
            {'name': 'Заказы', 'code': 'order', 'description': 'Управление заказами'},
            {'name': 'Товары', 'code': 'product', 'description': 'Управление товарами'},
            {'name': 'Магазины', 'code': 'shop', 'description': 'Управление магазинами'},
            {'name': 'Клиенты', 'code': 'client', 'description': 'Управление клиентами'},
        ]
        elements = {}
        for ed in elements_data:
            elem, _ = BusinessElement.objects.update_or_create(code=ed['code'], defaults=ed)
            elements[ed['code']] = elem

        self.stdout.write('Создаем правила доступа...')
        rules_data = [
            {'role': 'admin', 'element': 'order', 'can_read': True, 'can_read_all': True, 'can_create': True, 'can_update': True, 'can_update_all': True, 'can_delete': True, 'can_delete_all': True},
            {'role': 'admin', 'element': 'product', 'can_read': True, 'can_read_all': True, 'can_create': True, 'can_update': True, 'can_update_all': True, 'can_delete': True, 'can_delete_all': True},
            {'role': 'admin', 'element': 'shop', 'can_read': True, 'can_read_all': True, 'can_create': True, 'can_update': True, 'can_update_all': True, 'can_delete': True, 'can_delete_all': True},
            {'role': 'admin', 'element': 'client', 'can_read': True, 'can_read_all': True, 'can_create': True, 'can_update': True, 'can_update_all': True, 'can_delete': True, 'can_delete_all': True},

            {'role': 'manager', 'element': 'order', 'can_read': True, 'can_read_all': True, 'can_create': True, 'can_update': True, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},
            {'role': 'manager', 'element': 'product', 'can_read': True, 'can_read_all': True, 'can_create': True, 'can_update': False, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},
            {'role': 'manager', 'element': 'shop', 'can_read': True, 'can_read_all': False, 'can_create': False, 'can_update': False, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},
            {'role': 'manager', 'element': 'client', 'can_read': True, 'can_read_all': False, 'can_create': False, 'can_update': False, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},

            {'role': 'user', 'element': 'order', 'can_read': True, 'can_read_all': False, 'can_create': True, 'can_update': True, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},
            {'role': 'user', 'element': 'product', 'can_read': True, 'can_read_all': False, 'can_create': False, 'can_update': False, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},
            {'role': 'user', 'element': 'shop', 'can_read': True, 'can_read_all': False, 'can_create': False, 'can_update': False, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},
            {'role': 'user', 'element': 'client', 'can_read': True, 'can_read_all': False, 'can_create': False, 'can_update': False, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},

            {'role': 'guest', 'element': 'order', 'can_read': True, 'can_read_all': False, 'can_create': False, 'can_update': False, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},
            {'role': 'guest', 'element': 'product', 'can_read': True, 'can_read_all': False, 'can_create': False, 'can_update': False, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},
            {'role': 'guest', 'element': 'shop', 'can_read': True, 'can_read_all': False, 'can_create': False, 'can_update': False, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},
            {'role': 'guest', 'element': 'client', 'can_read': True, 'can_read_all': False, 'can_create': False, 'can_update': False, 'can_update_all': False, 'can_delete': False, 'can_delete_all': False},
        ]

        for rd in rules_data:
            AccessRule.objects.update_or_create(
                role=roles[rd['role']],
                element=elements[rd['element']],
                defaults=rd
            )

        self.stdout.write('Создаем тестовых пользователей...')
        if not User.objects.filter(email='admin@test.com').exists():
            admin = User.objects.create_user(
                email='admin@test.com',
                password='admin123',
                first_name='Админ',
                last_name='Тестов',
                role=roles['admin']
            )
            self.stdout.write(self.style.SUCCESS(f'Создан админ: {admin.email}'))

        if not User.objects.filter(email='manager@test.com').exists():
            manager = User.objects.create_user(
                email='manager@test.com',
                password='manager123',
                first_name='Менеджер',
                last_name='Тестов',
                role=roles['manager']
            )
            self.stdout.write(self.style.SUCCESS(f'Создан менеджер: {manager.email}'))

        if not User.objects.filter(email='user@test.com').exists():
            user = User.objects.create_user(
                email='user@test.com',
                password='user123',
                first_name='Пользователь',
                last_name='Тестов',
                role=roles['user']
            )
            self.stdout.write(self.style.SUCCESS(f'Создан пользователь: {user.email}'))

        self.stdout.write(self.style.SUCCESS('Готово! Данные загружены'))