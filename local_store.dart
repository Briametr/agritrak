import 'package:sqflite/sqflite.dart';
import 'package:path/path.dart';

class LocalStore {
  static Database? _db;
  static Future<Database> get db async {
    if (_db != null) return _db!;
    final path = join(await getDatabasesPath(), 'agritrack_local.db');
    _db = await openDatabase(path, version: 1, onCreate: (db, version) async {
      await db.execute('''CREATE TABLE sync_queue(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id TEXT NOT NULL UNIQUE,
        type TEXT NOT NULL,
        payload TEXT NOT NULL,
        created_at TEXT NOT NULL,
        attempts INTEGER NOT NULL DEFAULT 0
      )''');
    });
    return _db!;
  }
  static Future<int> pendingCount() async => (await (await db).rawQuery('SELECT COUNT(*) AS n FROM sync_queue')).first['n'] as int;
}
