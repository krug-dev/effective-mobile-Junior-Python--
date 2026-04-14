from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.utils import timezone


class UserManager(BaseUserManager):
    """Кастомный менеджер пользователей"""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email обязателен')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role_id', 1)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser):
    """Модель пользователя системы"""

    email = models.EmailField(unique=True, verbose_name='Email')
    first_name = models.CharField(max_length=100, blank=True, verbose_name='Имя')
    last_name = models.CharField(max_length=100, blank=True, verbose_name='Фамилия')
    patronymic = models.CharField(max_length=100, blank=True, verbose_name='Отчество')

    is_active = models.BooleanField(default=True, verbose_name='Активен')
    is_staff = models.BooleanField(default=False, verbose_name='Сотрудник')

    role = models.ForeignKey('Role', on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'users'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.email

    def has_perm(self, perm, obj=None):
        return True

    def has_module_perms(self, app_label):
        return True


class Session(models.Model):
    """Модель сессии пользователя"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    token = models.CharField(max_length=512, unique=True, verbose_name='JWT токен')
    expires_at = models.DateTimeField(verbose_name='Истекает')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создана')
    is_active = models.BooleanField(default=True, verbose_name='Активна')

    class Meta:
        db_table = 'sessions'
        verbose_name = 'Сессия'
        verbose_name_plural = 'Сессии'

    def __str__(self):
        return f'{self.user.email} - {self.created_at}'


class Role(models.Model):
    """Модель роли пользователя"""

    name = models.CharField(max_length=100, unique=True, verbose_name='Название')
    code = models.CharField(max_length=50, unique=True, verbose_name='Код')
    description = models.TextField(blank=True, verbose_name='Описание')
    is_admin = models.BooleanField(default=False, verbose_name='Админ')

    class Meta:
        db_table = 'roles'
        verbose_name = 'Роль'
        verbose_name_plural = 'Роли'

    def __str__(self):
        return self.name


class BusinessElement(models.Model):
    """Бизнес-элемент (объект ��оступа)"""

    name = models.CharField(max_length=100, verbose_name='Название')
    code = models.CharField(max_length=50, unique=True, verbose_name='Код')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        db_table = 'business_elements'
        verbose_name = 'Бизнес-элемент'
        verbose_name_plural = 'Бизнес-элементы'

    def __str__(self):
        return self.name


class AccessRule(models.Model):
    """Правило доступа роли к бизнес-элементу"""

    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='access_rules')
    element = models.ForeignKey(BusinessElement, on_delete=models.CASCADE, related_name='access_rules')

    can_read = models.BooleanField(default=False, verbose_name='Чтение своих')
    can_read_all = models.BooleanField(default=False, verbose_name='Чтение всех')
    can_create = models.BooleanField(default=False, verbose_name='Создание')
    can_update = models.BooleanField(default=False, verbose_name='Изменение своих')
    can_update_all = models.BooleanField(default=False, verbose_name='Изменение всех')
    can_delete = models.BooleanField(default=False, verbose_name='Удаление своих')
    can_delete_all = models.BooleanField(default=False, verbose_name='Удаление всех')

    class Meta:
        db_table = 'access_rules'
        verbose_name = 'Правило доступа'
        verbose_name_plural = 'Правила доступа'
        unique_together = ('role', 'element')

    def __str__(self):
        return f'{self.role.name} -> {self.element.name}'


class UserBusinessObject(models.Model):
    """Бизнес-объекты пользователя (для demo/mock)"""

    TYPE_CHOICES = [
        ('order', 'Заказ'),
        ('product', 'Товар'),
        ('shop', 'Магазин'),
        ('client', 'Клиент'),
    ]

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='business_objects')
    object_type = models.CharField(max_length=50, choices=TYPE_CHOICES, verbose_name='Тип объекта')
    name = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлен')

    class Meta:
        db_table = 'user_business_objects'
        verbose_name = 'Бизнес-объект'
        verbose_name_plural = 'Бизнес-объекты'

    def __str__(self):
        return f'{self.object_type}: {self.name} ({self.owner.email})'