package com.vinceretutal.molt

import android.content.ContentProvider
import android.content.ContentValues
import android.net.Uri
import android.os.Handler
import android.os.HandlerThread
import android.os.ParcelFileDescriptor
import com.chaquo.python.Python
import java.io.File
import java.io.FileNotFoundException

/**
 * Gives a connected PC what this app learned, and takes what the PC learned. See src/molt/sync.py.
 *
 *   content read  --uri content://com.vinceretutal.molt.sync/state/PC     {"origin", "mark", "version"}
 *   content read  --uri content://com.vinceretutal.molt.sync/export/PC    the ZIP file of the export
 *   content write --uri content://com.vinceretutal.molt.sync/import/PC    takes the ZIP file of the PC
 *
 * The manifest asks every caller for the permission DUMP. The ADB shell has it, and normal apps cannot get it. The import checks every file.
 */
class SyncProvider : ContentProvider() {
    private val writer by lazy { HandlerThread("sync").apply { start() } }
    override fun onCreate() = true

    override fun openFile(uri: Uri, mode: String): ParcelFileDescriptor {
        val app = context!!.molt
        val parts = uri.pathSegments
        val pc = parts.getOrNull(1)?.takeIf { it.matches(Regex("[0-9a-f]{12}")) } ?: throw FileNotFoundException("unknown address")
        if (!app.host.ready(20_000)) throw FileNotFoundException("Molt is still starting")
        val python = Python.getInstance().getModule("molt_phone")
        if (python.callAttr("busy").toBoolean()) throw FileNotFoundException("Molt is busy")
        val folder = File(app.cacheDir, "sync").apply { mkdirs() }
        return when (parts[0]) {
            "state" -> read(File(folder, "state.json").apply { writeText(python.callAttr("sync_state", pc).toString()) })
            // Only the text of a FileNotFoundException reaches the PC. sync.py reads "nothing to export" from it.
            "export" -> read(File(folder, "out.zip").also { file -> runCatching { python.callAttr("sync_export", pc, file.path) }.onFailure { throw FileNotFoundException(it.message ?: "The export failed") } })
            "import" -> {
                if ('w' !in mode) throw FileNotFoundException("only for writing")
                val file = File(folder, "in-${System.nanoTime()}.zip")
                ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_CREATE or ParcelFileDescriptor.MODE_TRUNCATE or ParcelFileDescriptor.MODE_READ_WRITE, Handler(writer.looper)) { fault ->
                    if (fault == null) runCatching { python.callAttr("sync_import", file.path) }.onFailure { android.util.Log.w("molt", "The file of the PC was not taken over", it) }
                    file.delete()
                }
            }
            else -> throw FileNotFoundException("unknown address")
        }
    }

    private fun read(file: File) = ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY)
    override fun getType(uri: Uri) = "application/octet-stream"
    override fun query(uri: Uri, p: Array<String>?, s: String?, a: Array<String>?, o: String?) = null
    override fun insert(uri: Uri, values: ContentValues?) = null
    override fun delete(uri: Uri, s: String?, a: Array<String>?) = 0
    override fun update(uri: Uri, values: ContentValues?, s: String?, a: Array<String>?) = 0
}
