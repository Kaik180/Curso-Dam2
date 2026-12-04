import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

// UNIT 03 - Flutter resumido 5.2
// ACTIVIDAD: App sencilla con 4 pantallas. Dos comparten un mismo Scaffold
// (ShellRoute) y las otras dos se eligen mediante un parámetro.
// (Las rutas están en act13_routes.dart)

class Screen1 extends StatelessWidget {
  const Screen1({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        const Text("Screen 1"),
        TextButton(
          onPressed: () => context.push("/act13/s2"),
          child: const Text("To Screen 2"),
        ),
        TextButton(
          onPressed: () => context.push("/act13/screen/3"),
          child: const Text("To Screen 3"),
        ),
        TextButton(
          onPressed: () => context.push("/act13/screen/4"),
          child: const Text("To Screen 4"),
        ),
      ],
    );
  }
}

class Screen2 extends StatelessWidget {
  const Screen2({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        const Text("Screen 2"),
        TextButton(
          onPressed: () => context.push("/act13/s1"),
          child: const Text("To Screen 1"),
        ),
      ],
    );
  }
}

class Screen3 extends StatelessWidget {
  const Screen3({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Screen 3 (sin Scaffold compartido)")),
      body: const Center(child: Text("Screen 3")),
    );
  }
}

class Screen4 extends StatelessWidget {
  const Screen4({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Screen 4 (sin Scaffold compartido)")),
      body: const Center(child: Text("Screen 4")),
    );
  }
}
