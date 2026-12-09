import 'package:flutter/material.dart';
import 'package:proyectito2/services/consulta.dart';
import 'package:proyectito2/widgets/panel_lista.dart';

// Versión 2: sin providers, la lista vive en el estado del widget
class ListaFutureBuilder extends StatefulWidget {
  const ListaFutureBuilder({super.key});

  @override
  State<ListaFutureBuilder> createState() => _ListaFutureBuilderState();
}

class _ListaFutureBuilderState extends State<ListaFutureBuilder> {
  final List<String> _elementos = [];
  Future<List<String>>? _futuro;

  Future<List<String>> _anadir() async {
    _elementos.add(await consulta());
    return _elementos;
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<List<String>>(
      future: _futuro,
      builder: (context, snapshot) {
        return PanelLista(
          titulo: 'FutureBuilder',
          explicacion: 'La lista se pierde al salir de la pantalla',
          color: Colors.orange,
          elementos: snapshot.data ?? [],
          cargando: snapshot.connectionState == ConnectionState.waiting,
          error: snapshot.error,
          onAnadir: () => setState(() {
            _futuro = _anadir();
          }),
        );
      },
    );
  }
}
