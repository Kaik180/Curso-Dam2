import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit4/act05_drift/database/app_database.dart';

// Pantalla para añadir o editar un componente.
// Si recibe un componente, se edita usando su id; si no, se crea uno nuevo.
class ComponenteFormScreen extends StatefulWidget {
  final AppDatabase db;
  final Componente? componente;
  const ComponenteFormScreen({required this.db, this.componente, super.key});

  @override
  State<ComponenteFormScreen> createState() => _ComponenteFormScreenState();
}

class _ComponenteFormScreenState extends State<ComponenteFormScreen> {
  final _tipoController = TextEditingController();
  final _descripcionController = TextEditingController();
  final _marcaController = TextEditingController();
  final _anyoController = TextEditingController();
  final _costeController = TextEditingController();

  @override
  void initState() {
    super.initState();
    // Si estamos editando, rellenamos los campos
    final componente = widget.componente;
    if (componente != null) {
      _tipoController.text = componente.tipo;
      _descripcionController.text = componente.descripcion;
      _marcaController.text = componente.marca;
      _anyoController.text = componente.anyo.toString();
      _costeController.text = componente.coste.toString();
    }
  }

  @override
  void dispose() {
    _tipoController.dispose();
    _descripcionController.dispose();
    _marcaController.dispose();
    _anyoController.dispose();
    _costeController.dispose();
    super.dispose();
  }

  Future<void> _guardar() async {
    final int? anyo = int.tryParse(_anyoController.text);
    final double? coste = double.tryParse(_costeController.text);
    if (anyo == null || coste == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('El año y el coste deben ser números')),
      );
      return;
    }

    final componente = widget.componente;
    if (componente == null) {
      await widget.db.addComponente(_tipoController.text,
          _descripcionController.text, _marcaController.text, anyo, coste);
    } else {
      await widget.db.updateComponente(componente.id, _tipoController.text,
          _descripcionController.text, _marcaController.text, anyo, coste);
    }
    if (mounted) Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    final bool editando = widget.componente != null;

    return Scaffold(
      appBar: AppBar(
        title: Text(editando ? 'Editar componente' : 'Nuevo componente'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            TextField(
              controller: _tipoController,
              decoration: const InputDecoration(labelText: 'Tipo (memoria, procesador...)'),
            ),
            TextField(
              controller: _descripcionController,
              decoration: const InputDecoration(labelText: 'Descripción'),
            ),
            TextField(
              controller: _marcaController,
              decoration: const InputDecoration(labelText: 'Marca'),
            ),
            TextField(
              controller: _anyoController,
              decoration: const InputDecoration(labelText: 'Año de fabricación'),
              keyboardType: TextInputType.number,
            ),
            TextField(
              controller: _costeController,
              decoration: const InputDecoration(labelText: 'Coste (€)'),
              keyboardType: TextInputType.number,
            ),
            const SizedBox(height: 16),
            FilledButton(
              onPressed: _guardar,
              child: Text(editando ? 'Guardar cambios' : 'Añadir'),
            ),
          ],
        ),
      ),
    );
  }
}
