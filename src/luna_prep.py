"""LUNA25 preprocessing used by paper 1 (~/paper_fm/nlst_prep.py one()). The three helpers are copied verbatim (logic unchanged)
from the paper-1 import (dicom_utils.resample_3d_volume / normalize_intensity / pad_or_crop_3d), so this project never imports from
the web-app directory. Equality with the paper-1 arrays is checked in score_pairs.py (check P1b)."""
import numpy as np
import SimpleITK as sitk


def resample_3d_volume(volume, current_spacing, target_spacing=[1.0, 1.0, 1.0]):
    sitk_img = sitk.GetImageFromArray(volume)
    sitk_img.SetSpacing((current_spacing[2], current_spacing[1], current_spacing[0]))  # x, y, z
    orig_size = sitk_img.GetSize(); orig_spacing = sitk_img.GetSpacing()
    new_size = [int(round(orig_size[i] * orig_spacing[i] / target_spacing[i])) for i in range(3)]
    r = sitk.ResampleImageFilter(); r.SetInterpolator(sitk.sitkLinear); r.SetOutputSpacing(target_spacing); r.SetSize(new_size)
    r.SetOutputDirection(sitk_img.GetDirection()); r.SetOutputOrigin(sitk_img.GetOrigin()); r.SetTransform(sitk.Transform())
    return sitk.GetArrayFromImage(r.Execute(sitk_img))


def normalize_intensity(volume):
    v = np.clip(volume, -1000.0, 400.0)
    return ((v - -1000.0) / (400.0 - -1000.0)).astype(np.float32)


def pad_or_crop_3d(volume, target_shape, pad_value=0.0):
    pad_width, slice_args = [], []
    for cur, tar in zip(volume.shape, target_shape):
        if cur < tar:
            d = tar - cur; pad_width.append((d // 2, d - d // 2)); slice_args.append(slice(None))
        else:
            d = cur - tar; pad_width.append((0, 0)); slice_args.append(slice(d // 2, d // 2 + tar))
    v = volume[tuple(slice_args)]
    if any(p[0] > 0 or p[1] > 0 for p in pad_width): v = np.pad(v, pad_width, mode="constant", constant_values=pad_value)
    return v


def one(block, spacing):
    """= ~/paper_fm/nlst_prep.py one(), taking the block and spacing directly."""
    p = resample_3d_volume(block.astype(np.float32), list(spacing), [1.0, 1.0, 1.0])
    cnn = normalize_intensity(pad_or_crop_3d(p, (64, 64, 64), pad_value=-1000.0)).astype(np.float16)
    fm = np.clip((pad_or_crop_3d(p, (50, 50, 50), pad_value=-1024.0) + 1024.0) / 4096.0, 0, 1).astype(np.float16)
    raw = np.round(pad_or_crop_3d(p, (64, 64, 64), pad_value=-1024.0)).astype(np.int16)
    return cnn, fm, raw
