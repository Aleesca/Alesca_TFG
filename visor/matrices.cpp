#include <carb/BindingsUtils.h>
#include <pybind11/numpy.h>
#include <usdrt/gf/matrix.h>
#include <usdrt/scenegraph/usd/usd/stage.h>

#include <algorithm>
#include <cmath>
#include <vector>

CARB_BINDINGS("plantasim.matrices")
namespace py = pybind11;

// USD usa giros por filas y cuaterniones (x, y, z, w). Elegir la componente
// mayor conserva el signo de la versión NumPy incluso cerca de media vuelta.
py::array_t<float> cuaterniones(py::array_t<double, py::array::c_style> giros) {
    if (giros.ndim() != 4 || giros.shape(2) != 3 || giros.shape(3) != 3)
        throw py::value_error("Se espera un giro de 3 × 3 por persona y junta");
    py::array_t<float> salida({giros.shape(0), giros.shape(1), py::ssize_t(4)});
    const double* r = giros.data();
    float* q = salida.mutable_data();
    for (py::ssize_t n = 0; n < giros.size(); n += 9, r += 9, q += 4) {
        const double x = r[0], y = r[4], z = r[8];
        const double diag[] = {1 + x - y - z, 1 - x + y - z, 1 - x - y + z, 1 + x + y + z};
        const auto i = std::max_element(diag, diag + 4) - diag;
        const double resta[] = {r[5] - r[7], r[6] - r[2], r[1] - r[3]};
        double v[4];
        if (i == 3) {
            std::copy_n(resta, 3, v);
            v[3] = diag[3];
        } else {
            for (int j = 0; j < 3; ++j) v[j] = i == j ? diag[i] : r[3 * i + j] + r[3 * j + i];
            v[3] = resta[i];
        }
        const double norma = std::sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2] + v[3] * v[3]);
        for (int j = 0; j < 4; ++j) q[j] = static_cast<float>(v[j] / norma);
    }
    return salida;
}

// Un lote de cambios por cuadro. Seleccionar toda la planta para escritura
// también invalidaría transformaciones de miles de nodos inmóviles.
class Matrices {
    usdrt::UsdStageRefPtr stage;
    usdrt::TfToken nombre{"omni:fabric:localMatrix"};
    std::vector<usdrt::UsdAttribute> atributos;

public:
    explicit Matrices(uint64_t id) : stage(usdrt::UsdStage::Attach(omni::fabric::UsdStageId{id})) {}

    bool vincular(size_t i, const std::string& ruta) {
        auto atributo = stage->GetPrimAtPath(usdrt::SdfPath(ruta)).GetAttribute(nombre);
        if (!atributo.IsValid()) return false;
        if (i >= atributos.size()) atributos.resize(i + 1);
        atributos[i] = atributo;
        return true;
    }

    void aplicar(py::array_t<uint32_t, py::array::c_style> ids,
                 py::array_t<double, py::array::c_style> datos) {
        if (ids.ndim() != 1 || datos.ndim() != 2 || datos.shape(1) != 16 ||
            datos.shape(0) != ids.size())
            throw py::value_error("Se necesita una matriz por instancia");
        for (py::ssize_t k = 0; k < ids.size(); ++k) {
            auto i = ids.data()[k];
            usdrt::GfMatrix4d m;
            std::copy_n(datos.data(k), 16, m.data());
            if (!atributos.at(i).Set(m))
                throw py::value_error("No se pudo mover la instancia " + std::to_string(i));
        }
    }
};

PYBIND11_MODULE(_matrices, m) {
    m.def("cuaterniones", &cuaterniones);
    py::class_<Matrices>(m, "Matrices")
        .def(py::init<uint64_t>())
        .def("vincular", &Matrices::vincular)
        .def("aplicar", &Matrices::aplicar);
}
