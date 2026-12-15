# -*- coding: utf-8 -*-
{
 'name': "lista_tareas",
 # Deberemos poner una pequeña síntesis a nuestro módulo que aparecerá en el menú
 'summary': "Sencilla Lista de tareas",
 # Debemos poner una descripción de nuestro módulo
 'description': """
 Sencilla lista de tareas utilizadas para crear un nuevo módulo con un nuevo modelo
de datos
 """,
 'author': "Sergi García",
 'website': "https://apuntesfpinformatica.es",
 # Indicamos que es una aplicación
 'application': True,
 # Categorías disponibles:
 #
#https://github.com/odoo/odoo/blob/17.0/odoo/addons/base/data/ir_module_category_data.x
#ml
 'category': 'Productivity',
 'version': '0.1',
 # Módulos necesarios para que este funcione correctamente
 'depends': ['base'],
 # Esto siempre se carga
 'data': [
 # Política de acceso del modelo. Lo dejamos comentado por ahora
  'security/ir.model.access.csv',
 # Vistas: acción, menús y vista de lista
 'views/views.xml',
 ]
 # only loaded in demonstration mode
 # Los datos de demostración solo se instalan en bases de datos creadas con datos
#demo, nunca en producción
 #'demo': [
 # 'demo/demo.xml',
 #],
}

