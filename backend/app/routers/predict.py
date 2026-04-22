from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from app.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/eeg", tags=["Predykcja EEG"])


@router.post("/predict-edf")
async def predict_edf(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    if not file.filename.endswith('.edf'):
        raise HTTPException(status_code=400, detail="Plik musi mieć rozszerzenie .edf")

    try:
        edf_bytes = await file.read()
        from app.predictor import predict_from_edf
        result = predict_from_edf(edf_bytes)

        if result.get("error"):
            raise HTTPException(status_code=422, detail=result["error"])

        return result

    except HTTPException:
        raise
    except FileNotFoundError:
        raise HTTPException(
            status_code=503,
            detail="Model niedostępny — sprawdź czy pliki ml/eegnet_ea_csp.onnx i ml/csp_filters_W.npy istnieją"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Błąd analizy: {str(e)}")
