from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin, User
from django.db import models
from container.models import Container

class Transportation(models.Model):
    STATUS_CHOICES = (
        (1, 'Введён'),
        (2, 'В работе'),
        (3, 'Завершен'),
        (4, 'Отклонен'),
        (5, 'Удален')
    )

    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name="Статус")
    date_created = models.DateTimeField(verbose_name="Дата создания", blank=True, null=True)
    date_formation = models.DateTimeField(verbose_name="Дата формирования", blank=True, null=True)
    date_complete = models.DateTimeField(verbose_name="Дата завершения", blank=True, null=True)

    owner = models.ForeignKey(User, on_delete=models.DO_NOTHING, verbose_name="Создатель", related_name='owner', null=True)
    moderator = models.ForeignKey(User, on_delete=models.DO_NOTHING, verbose_name="Оператор", related_name='moderator', blank=True,  null=True)

    vehicle = models.CharField(blank=True, null=True)
    date = models.DateField(blank=True, null=True)

    def __str__(self):
        return "Перевозка №" + str(self.pk)

    class Meta:
        verbose_name = "Перевозка"
        verbose_name_plural = "Перевозки"
        db_table = "transportations"
        ordering = ('-date_formation', )


class ContainerTransportation(models.Model):
    container = models.ForeignKey(Container, on_delete=models.DO_NOTHING, blank=True, null=True)
    transportation = models.ForeignKey(Transportation, on_delete=models.DO_NOTHING, blank=True, null=True)
    count = models.IntegerField(default=0)

    def __str__(self):
        return "м-м №" + str(self.pk)

    class Meta:
        verbose_name = "м-м"
        verbose_name_plural = "м-м"
        db_table = "container_transportation"
        ordering = ('pk', )
        constraints = [
            models.UniqueConstraint(fields=['container', 'transportation'], name="container_transportation_constraint")
        ]
