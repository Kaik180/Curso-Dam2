import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:proyectito2/providers/elementos_provider.dart';
import 'package:proyectito2/widgets/panel_lista.dart';

// Versión 1: la lista vive en un provider asíncrono, fuera del widget
class ListaProvider extends ConsumerWidget {
  const ListaProvider({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final elementos = ref.watch(elementosProvider);

    return PanelLista(
      titulo: 'AsyncNotifier',
      explicacion: 'La lista se conserva al cambiar de pantalla',
      color: Colors.blue,
      elementos: elementos.value ?? [],
      cargando: elementos.isLoading,
      error: elementos.error,
      onAnadir: () => ref.read(elementosProvider.notifier).anadir(),
    );
  }
}
