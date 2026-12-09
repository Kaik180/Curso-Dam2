import 'package:flutter/material.dart';

// Aspecto común de las dos listas; cambian el color, los textos y los datos
class PanelLista extends StatelessWidget {
  const PanelLista({
    super.key,
    required this.titulo,
    required this.explicacion,
    required this.color,
    required this.elementos,
    required this.cargando,
    required this.onAnadir,
    this.error,
  });

  final String titulo;
  final String explicacion;
  final MaterialColor color;
  final List<String> elementos;
  final bool cargando;
  final VoidCallback onAnadir;
  final Object? error;

  @override
  Widget build(BuildContext context) {
    return Card(
      color: color.shade50,
      child: Padding(
        padding: const EdgeInsets.all(8),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              titulo,
              textAlign: TextAlign.center,
              style: TextStyle(
                color: color.shade900,
                fontWeight: FontWeight.bold,
              ),
            ),
            Text(
              explicacion,
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 12),
            ),
            const SizedBox(height: 8),
            ElevatedButton(
              style: ElevatedButton.styleFrom(
                backgroundColor: color.shade700,
                foregroundColor: Colors.white,
              ),
              onPressed: cargando ? null : onAnadir,
              child: const Text('Añadir'),
            ),
            if (cargando) CircularProgressIndicator(color: color),
            if (error != null) Text('Error: $error'),
            Flexible(
              child: ListView.builder(
                shrinkWrap: true,
                itemCount: elementos.length,
                itemBuilder: (context, index) => ListTile(
                  title: Text(elementos[index], textAlign: TextAlign.center),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
