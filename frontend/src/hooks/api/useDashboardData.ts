import { useQuery } from "@tanstack/react-query";
import axiosInstance from "@/api/axiosInstance";

export function useInformeMensual(anio: number, mes: number) {
  return useQuery({
    queryKey: ["informe-mensual", anio, mes],
    queryFn: () =>
      axiosInstance
        .get("/dashboard/informe-mensual", { params: { anio, mes } })
        .then((r) => r.data),
  });
}

export function useInformeAnual(anio: number) {
  return useQuery({
    queryKey: ["informe-anual", anio],
    queryFn: () =>
      axiosInstance.get("/dashboard/informe-anual", { params: { anio } }).then((r) => r.data),
  });
}

export function useComparativo(anioActual: number, anioAnterior: number) {
  return useQuery({
    queryKey: ["comparativo", anioActual, anioAnterior],
    queryFn: () =>
      axiosInstance
        .get("/dashboard/comparativo", {
          params: { anio_actual: anioActual, anio_anterior: anioAnterior },
        })
        .then((r) => r.data),
  });
}

export function useTickets(filtros: Record<string, string | number | undefined>) {
  return useQuery({
    queryKey: ["tickets", filtros],
    queryFn: () => axiosInstance.get("/tickets", { params: filtros }).then((r) => r.data),
  });
}

export function useCargaPorPropietario(anio: number, mesDesde?: number) {
  return useQuery({
    queryKey: ["carga-por-propietario", anio, mesDesde],
    queryFn: () =>
      axiosInstance
        .get("/dashboard/carga-por-propietario", { params: { anio, mes_desde: mesDesde } })
        .then((r) => r.data),
  });
}

export function useComparativoMensual(anioActual: number, anioAnterior: number, mesHasta: number) {
  return useQuery({
    queryKey: ["comparativo-mensual", anioActual, anioAnterior, mesHasta],
    queryFn: () =>
      axiosInstance
        .get("/dashboard/comparativo-mensual", {
          params: { anio_actual: anioActual, anio_anterior: anioAnterior, mes_hasta: mesHasta },
        })
        .then((r) => r.data),
  });
}
