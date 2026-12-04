import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:unit3_activities_app/unit4/act03_async_notifier/api_notifier.dart';

// UNIT 04 - Flutter avanzado resumido 3.3 (AsyncNotifier)
// ACTIVIDAD: App con dos ventanas. En una se escribe en un TextField el
// endpoint de la API healthys. Si es incorrecto devuelve error; si es correcto
// guarda la información, que se verá en la otra ventana.

// Ventana 1: escribir el endpoint y conectar
class ApiEndpointScreen extends ConsumerStatefulWidget {
  const ApiEndpointScreen({super.key});

  @override
  ConsumerState<ApiEndpointScreen> createState() => _ApiEndpointScreenState();
}

class _ApiEndpointScreenState extends ConsumerState<ApiEndpointScreen> {
  final _controller = TextEditingController(text: '/api/entrants');

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final apiState = ref.watch(apiProviderAsync);

    return Scaffold(
      appBar: AppBar(title: const Text('Conectar a la API')),
      body: Column(
        children: [
          TextField(
            controller: _controller,
            decoration: const InputDecoration(labelText: 'Endpoint'),
          ),
          FilledButton(
            onPressed: () => ref
                .read(apiProviderAsync.notifier)
                .conectar(_controller.text.trim()),
            child: const Text('Conectar'),
          ),
          apiState.when(
            data: (datos) => const Text('Información guardada'),
            error: (error, stackTrace) => Text("Error: $error"),
            loading: () => const Text("En espera"),
          ),
          ElevatedButton(
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(builder: (context) => const ApiDatosScreen()),
              );
            },
            child: const Text('Ver la información'),
          ),
        ],
      ),
    );
  }
}

// Ventana 2: muestra la información guardada
class ApiDatosScreen extends ConsumerWidget {
  const ApiDatosScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final apiState = ref.watch(apiProviderAsync);

    return Scaffold(
      appBar: AppBar(title: const Text('Información')),
      body: SingleChildScrollView(
        child: apiState.when(
          data: (datos) => Text(datos),
          error: (error, stackTrace) => Text("Error: $error"),
          loading: () => const Text("En espera"),
        ),
      ),
    );
  }
}
