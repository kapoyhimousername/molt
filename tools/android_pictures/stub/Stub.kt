// Stands in for Chaquopy: the answers of the engine come from files that data.py wrote.
package com.chaquo.python
import com.vinceretutal.molt.Host
import org.json.JSONObject
import org.json.JSONTokener
import java.io.File
open class PyObject(val text: String = "") {
    fun toBoolean() = false
    override fun toString() = text
    operator fun get(k: String): PyObject? = PyObject(System.getProperty("molt.data")!!)
    fun callAttr(k: String, vararg a: Any?): PyObject {
        if (k == "start") host = a[0] as Host
        if (k == "call") { val f = File(System.getProperty("molt.answers")!!, "${a[0]}.json"); host!!.emit("reply", JSONObject().put("id", a[1]).put("ok", f.exists()).put("data", if (f.exists()) JSONTokener(f.readText()).nextValue() else "none").toString()) }
        return this
    }
    companion object { var host: Host? = null }
}
class Python { fun getModule(n: String) = PyObject(); companion object { private var on = false; @JvmStatic fun getInstance() = Python(); @JvmStatic fun isStarted() = on; @JvmStatic fun start(p: Any) { on = true } } }
