import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:unit3_activities_app/routing/app_router.dart';

void main() {
  // ProviderScope necesario para Riverpod (UNIT 04)
  runApp(const ProviderScope(child: MainApp()));
}

class MainApp extends StatelessWidget {
  const MainApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp.router(
      title: 'Actividades PMDM',
      debugShowCheckedModeBanner: false,
      routerConfig: appRouter,
    );
  }
}
