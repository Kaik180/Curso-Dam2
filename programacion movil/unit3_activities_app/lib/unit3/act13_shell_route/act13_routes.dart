import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:unit3_activities_app/unit3/act13_shell_route/screens.dart';

final List<RouteBase> act13Routes = [
  // Screen1 y Screen2 comparten el mismo Scaffold con un ShellRoute
  ShellRoute(
    routes: [
      GoRoute(path: "/act13/s1", builder: (context, state) => const Screen1()),
      GoRoute(path: "/act13/s2", builder: (context, state) => const Screen2()),
    ],
    builder: (context, state, child) {
      return Scaffold(
        appBar: AppBar(title: const Text("Scaffold compartido")),
        body: child,
      );
    },
  ),
  // Screen3 y Screen4 se eligen mediante un parámetro
  GoRoute(
    path: "/act13/screen/:number",
    builder: (context, state) {
      final String? number = state.pathParameters['number'];
      switch (number) {
        case '3':
          return const Screen3();
        case '4':
          return const Screen4();
        default:
          return const Text("Pantalla no encontrada");
      }
    },
  ),
];
