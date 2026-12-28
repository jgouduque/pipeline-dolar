select *
from (
    values
        ('USD', 'Dólar dos Estados Unidos', 'Estados Unidos'),
        ('EUR', 'Euro', 'Zona do Euro'),
        ('GBP', 'Libra Esterlina', 'Reino Unido')
) as t(moeda_key, nome, pais)