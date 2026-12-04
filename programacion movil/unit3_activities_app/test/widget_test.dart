import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:unit3_activities_app/main.dart';

void main() {
  testWidgets('El menú muestra las actividades', (WidgetTester tester) async {
    await tester.pumpWidget(const ProviderScope(child: MainApp()));

    expect(find.text('Actividades PMDM'), findsOneWidget);
    expect(find.text('UNIT 03'), findsOneWidget);
  });

  testWidgets('Contador: incrementar, decrementar y reset', (WidgetTester tester) async {
    await tester.pumpWidget(const ProviderScope(child: MainApp()));

    await tester.tap(find.text('01. Contador: decrementar y reset'));
    await tester.pumpAndSettle();

    await tester.tap(find.byIcon(Icons.add));
    await tester.tap(find.byIcon(Icons.add));
    await tester.pump();
    expect(find.text('2'), findsOneWidget);

    await tester.tap(find.byIcon(Icons.remove));
    await tester.pump();
    expect(find.text('1'), findsOneWidget);

    await tester.tap(find.byIcon(Icons.refresh));
    await tester.pump();
    expect(find.text('0'), findsOneWidget);
  });
}
