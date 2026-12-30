#include <carb/BindingsUtils.h>
#include <pybind11/numpy.h>
#include <usdrt/gf/matrix.h>
#include <usdrt/scenegraph/usd/usd/stage.h>

#include <algorithm>
#include <vector>

CARB_BINDINGS("plantasim.matrices")
namespace py = pybind11;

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
    py::class_<Matrices>(m, "Matrices")
        .def(py::init<uint64_t>())
        .def("vincular", &Matrices::vincular)
        .def("aplicar", &Matrices::aplicar);
}
