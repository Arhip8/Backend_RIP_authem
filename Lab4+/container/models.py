from django.db import models

class Container(models.Model):
    STATUS_CHOICES = (
        (1, 'Действует'),
        (2, 'Удалена'),
    )

    name = models.CharField(max_length=100, verbose_name="Название")
    description = models.TextField(max_length=500, verbose_name="Описание",)
    status = models.IntegerField(choices=STATUS_CHOICES, default=1, verbose_name="Статус")
    image = models.ImageField(verbose_name="Фото", blank=True, null=True)

    weight = models.IntegerField()

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Контейнер"
        verbose_name_plural = "Контейнеры"
        db_table = "containers"
        ordering = ("pk",)
