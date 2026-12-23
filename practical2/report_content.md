# Практикум 2. Blender-модель в дополненной реальности на Unreal Engine

Отчёт описывает перенос процедурного персонажа, собранного в Blender на Python (bpy) из примитивов — робот с корпусом и головой из скруглённых кубов, конечностями из цилиндров, светящимися глазами и металлическим материалом, — в AR-приложение Unreal Engine для Android. Unreal на машине не установлен, поэтому вместо снимков редактора — точные настройки, скрипты и графы; места для снимков помечены явно.

## 1. Цель работы

Собрать на Unreal Engine 5.3–5.5 мобильное AR-приложение под Android + ARCore, которое ставит Blender-модель на реальную поверхность по касанию, удерживает её при движении камеры и (дополнительно) показывает на распознанной метке.

Задачи: экспортировать модель FBX; создать проект Handheld AR с плагинами Google ARCore и AR Utilities; настроить Android; собрать `BP_ARCharacter`; реализовать постановку по касанию и C++-вариант; собрать APK и установить через `adb`; выполнить часть с меткой. Движок и устройство недоступны, поэтому результат — конвейер и артефакты (скрипт, настройки, граф, C++-класс), а не видео с телефона.

## 2. Используемое ПО и оборудование

| Компонент | Версия | Назначение |
|---|---|---|
| Blender | 4.x (4.0–4.2) | Модель робота, `bpy`, экспорт FBX |
| Unreal Engine + шаблон Handheld AR | 5.3–5.5 | Движок и заготовка AR-проекта |
| Плагины Google ARCore / AR Utilities | в составе UE 5.3–5.5 | ARCore-бэкенд; passthrough-материалы |
| Android Studio | Koala 2024.1.2 (UE 5.5), Flamingo 2022.2.1 (5.3–5.4) | SDK Manager |
| Android SDK / Build-Tools / NDK | 34 / 34.0.0 / r25b | Компиляция, `targetSdk 34` |
| OpenJDK | 17.0.6 | Gradle |
| Смартфон + Google Play Services for AR | Android 8.0+ (API 26), 64-bit ARM, ARCore | Запуск и трекинг |

Версии — по документации Epic для UE 5.5: SDK 34, NDK r25b, JDK 17, API 26+, целевой 34; поддерживаются Android 8.0+, ES 3.2, Vulkan 1.1 (Android 10+).

## 3. Конвейер работы

1. Подготовка модели: трансформации, единицы, origin в ступнях, объединение примитивов.
2. Экспорт FBX скриптом `export_fbx.py`.
3. Проект Games → Handheld AR, Mobile, плагины Google ARCore и AR Utilities.
4. Android: SDK 26/34, ARM64, Vulkan + ES3.2, Enable ARCore.
5. Импорт с контролем масштаба, материалы, `BP_ARCharacter`.
6. Логика касания: AR line trace → спавн → `Pin Component`.
7. Упаковка `Android (ASTC)` → `adb install -r`.
8. Метка: AR Candidate Image → ARSessionConfig → `arcoreimg`.

## 4. Экспорт модели из Blender

### 4.1 Требования к трансформациям и единицам

У каждого примитива свой масштаб, у цилиндров — ещё и поворот. FBX уносит это в иерархию узлов, и Unreal получает меш с ненулевыми Scale и Rotation: деталь «лежит на боку», нормали и коллизия неверны. Перед экспортом — **Object → Apply → All Transforms** (`Ctrl+A`) либо `bpy.ops.object.transform_apply(...)`.

Origin персонажа, стоящего на столе, обязан быть в ступнях по центру (3D-курсор в начало координат → **Object → Set Origin → Origin to 3D Cursor**). Blender считает в метрах, Unreal — в сантиметрах: робот ростом 1,8 м должен иметь габарит по Z ≈180 см. Оси: Blender Z-up, FBX Y-up, Unreal разворачивает обратно; в экспортёре — `axis_forward='-Z'`, `axis_up='Y'` (Z Up поворачивает модель на 90°).

### 4.2 Параметры экспорта FBX

| Параметр | Значение | Зачем |
|---|---|---|
| Include → Selected Objects | включено | Только персонаж |
| Apply Scalings / Apply Unit | FBX All / вкл. | Масштаб единиц пишется в заголовок FBX |
| Smoothing / Apply Modifiers | Face / вкл. | Сохраняются фаски и Subdivision |
| Normals, UVs | включено | Без нормалей Unreal пересчитает их по-своему, без UV не лягут материалы |

Unreal создаёт отдельный Static Mesh на каждый mesh-объект FBX, поэтому части объединяют заранее (**Object → Join**): слоты материалов сохраняются. Bevel с 3 сегментами и Subdivision Level 1 дают десятки тысяч треугольников, а бюджет персонажа в мобильном AR — 30–60 тыс.

### 4.3 Типичные ошибки

1. **Не применены трансформации** — модель повёрнута на 90°, конечности смотрят в стороны.
2. **Масштаб ×100 или ×0,01** — «гигант» (камера внутри модели) или «невидимка»; диагностика по Bounds.
3. **Потеря материалов** — FBX не переносит узлы Principled BSDF и Emission; светящиеся глаза собирают заново.
4. **Экспорт без модификаторов и без UV** — фаски исчезают, материал ложится «шахматкой»; пустышки в иерархии дают смещённый pivot.

### 4.4 Скрипт export_fbx.py

```python
# -*- coding: utf-8 -*-
"""Экспорт модели персонажа из Blender в FBX для Unreal Engine."""
import bpy


def apply_all_transforms() -> None:
    """Применяет масштаб и поворот ко всем выделенным объектам."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


def export_fbx(path: str) -> None:
    """Сохраняет выделенные объекты в FBX с настройками под Unreal."""
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        apply_scale_options='FBX_SCALE_ALL',
        axis_forward='-Z',
        axis_up='Y',
        mesh_smooth_type='FACE',
        use_mesh_modifiers=True,
        add_leaf_bones=False,
        path_mode='COPY',
        embed_textures=True,
    )


if __name__ == '__main__':
    apply_all_transforms()
    export_fbx('/tmp/MyCharacter.fbx')
    print('Экспортировано в /tmp/MyCharacter.fbx')
```

Запуск: Blender → **Scripting** → **Open** → `export_fbx.py` → **Run Script** (или `blender --background --python export_fbx.py`); в Windows путь `/tmp` заменяют.

[МЕСТО ДЛЯ СКРИНШОТА: Blender с выделенным роботом, панель экспорта FBX, консоль с сообщением «Экспортировано в /tmp/MyCharacter.fbx».]

## 5. Создание AR-проекта в Unreal

### 5.1 Шаблон и плагины

Epic Games Launcher → **Unreal Engine 5.5** → **Launch** → **New Project** → **Games** → **Handheld AR** → **Next**; **Mobile**, **Scalable**, имя `AR_Character`. Шаблон даёт `HandheldARBlankMap`, `BP_ARGameMode`, `BP_ARPawn`, `BP_MainMenu`, `BP_Plane` и `BP_Placeable` в папке `Handheld AR`; постановка по касанию уже реализована. Шаблон есть в списке только при установленной поддержке мобильных платформ (Android/iOS в установщике движка); иначе создают **Blank (Mobile)** и включают плагины вручную.

Плагины: **Edit → Plugins → Augmented Reality** — **Google ARCore** (обязателен), **Apple ARKit** (только iOS), **AR Utilities** (passthrough); затем **Restart Now**.

### 5.2 Настройки проекта

**Edit → Project Settings → Platforms → Android → APK Packaging**: Package Name `com.company.archaracter`; **Minimum SDK Version 26** (ARCore — Android 7.0/API 24, UE 5.3+ — Android 8.0/API 26); **Target SDK Version 34** (UE 5.4.4+; в 5.3–5.4.3 Epic рекомендует 33); **Configure Now → Accept SDK License**.

**Build**: **Support ARM64** (обязательно для ARCore и Play Store), **Support Vulkan**, **Support OpenGL ES3.2**. Пункта ES3.1 в UE 5.3–5.5 нет: это минимальный feature level мобильного рендера, а галочка называется ES3.2. **Multi-Texture Formats**: **Include ASTC Textures**, приоритет 0.9. Раздел **ARCore**: **Enable ARCore** — без него сессия не стартует. Пути JDK/SDK/NDK — в **Android SDK**, установка — **Platforms → Android → Install SDK** (Turnkey, UE 5.4+).

[МЕСТО ДЛЯ СКРИНШОТА: Project Settings → Android: APK Packaging со значениями 26/34 и раздел ARCore с включённым Enable ARCore.]

## 6. Импорт модели и настройка материалов

### 6.1 Диалог импорта

Content Browser → **Import** → `MyCharacter.fbx`:

| Параметр | Значение |
|---|---|
| Import Uniform Scale | 100 (метры Blender → сантиметры Unreal) |
| Combine Meshes / Convert Scene Unit | включено |
| Normal Import Method (Import Normals) | Import Normals |
| Import Materials / Import Textures | включено |
| Auto Generate Collision | включено |

### 6.2 Контроль масштаба

Множитель 100 компенсирует отсутствие единиц в файле. При `Apply Scalings = FBX All` коэффициент уже в заголовке, Unreal с Convert Scene Unit пересчитывает размеры сам: у робота 1,8 м габарит по Z ≈180 см. Если вышло 18 000 см, ставят **Import Uniform Scale = 1.0** и импортируют заново.

### 6.3 Blueprint-актор BP_ARCharacter

**Add → Blueprint Class → Actor**, имя `BP_ARCharacter`: **DefaultSceneRoot** в начале координат, дочерний **Static Mesh** с мешем и **Scale 1.0**, коллизия `Query Only`. Если origin не в ступнях, меш смещают по Z на половину высоты (`-90` при росте 180 см); для шаблона актор наследуют от `BP_Placeable`.

[МЕСТО ДЛЯ СКРИНШОТА: Content Browser с MyCharacter, M_Robot_Body, M_Robot_Eyes, BP_ARCharacter и вьюпорт с роботом.]

### 6.4 Материалы

Импорт создаёт материал с константным Base Color; Metallic, Roughness и Emission не переносятся. `M_Robot_Body`: Base Color (0.08, 0.09, 0.10), Metallic 0.9, Roughness 0.35 (ниже 0.3 металл на мобильном рендере почти чёрный). `M_Robot_Eyes`: Emissive (0.1, 0.7, 1.0) ×4–6; проверка в **Preview Platform → Android**.

## 7. Логика постановки объекта по касанию

### 7.1 AR-сессия

`ARSessionConfig` (в шаблоне `D_ARSessionConfig`): **World Alignment = Gravity**, **Session Type = World**, **Horizontal Plane Detection** включено, **Enable Auto Focus** включено. Сессия стартует нодой **Start AR Session**; в шаблоне вызов уже есть в `BP_ARPawn`.

### 7.2 Граф Blueprint по шагам

1. **Event Input Touch** (Finger Index = 0); в **Project Settings → Engine → Input → Default Touch Interface** — `None`, иначе джойстики перехватят касания.
2. **Branch** по `Touch Type == Began`, иначе спавн сработает дважды.
3. **Line Trace Tracked Objects**: `Test Plane Extents` и `Test Plane Boundary Polygon` = true, `Test Feature Points` = false; затем **Length > 0 → Branch**.
4. **Break FARTraceResult → Get Local To World Transform → Break Transform** — поза по нормали.
5. **Spawn Actor from Class** (`BP_ARCharacter`), `Always Spawn`.
6. **Pin Component**: корневой компонент актора, тот же трансформ, `Tracked Geometry` из `FARTraceResult`.
7. Ограничение одним экземпляром (`Do Once`).

Альтернатива — **Line Trace By Channel** (`Visibility`) из **Deproject Screen to World**, затем **Break Hit Result** и **Make Rot from Z** по `Impact Normal`. Луч работает с коллайдерами акторов (в шаблоне плоскости — `BP_Plane`), а AR-трассировка обращается к геометрии ARCore напрямую.

[МЕСТО ДЛЯ СКРИНШОТА: граф BP_ARPawn: Input Touch → Branch → Line Trace Tracked Objects → Break FARTraceResult → Spawn Actor → Pin Component.]

### 7.3 Таблица узлов

| Узел | Назначение | Параметры |
|---|---|---|
| Event Input Touch | Касание экрана | Finger Index = 0 |
| Line Trace Tracked Objects | Хит-тест по AR-геометрии | Test Plane Extents = true, Feature Points = false |
| Get Local To World Transform | Поза плоскости | Target — `FARTraceResult` |
| Spawn Actor from Class | Создание модели | Class = `BP_ARCharacter`, Always Spawn |
| Pin Component | Привязка к плоскости | Component, Transform, Tracked Geometry |
| Line Trace By Channel | Альтернатива через коллизию | Channel = Visibility, Ignore Self |
| Make Rot from Z | Поворот по нормали | Z = Impact Normal |

### 7.4 Вариант на C++

Требуется модуль `AugmentedReality` в `PublicDependencyModuleNames` в `Build.cs`.

```cpp
// ARPlacer.h
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "ARPlacer.generated.h"

/** Ставит модель в точку касания по AR-геометрии и закрепляет её на плоскости. */
UCLASS()
class ARCHARACTER_API AARPlacer : public AActor
{
    GENERATED_BODY()

public:
    AARPlacer();

    /** Класс модели, которую ставим в AR (BP_ARCharacter). */
    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AR")
    TSubclassOf<AActor> ModelClass;

    /** Спавнит модель по экранной точке. nullptr, если плоскость не найдена. */
    UFUNCTION(BlueprintCallable, Category = "AR")
    AActor* SpawnOnHit(const FVector2D& ScreenPosition);
};
```

```cpp
// ARPlacer.cpp
#include "ARPlacer.h"

#include "ARBlueprintLibrary.h"
#include "ARTraceResult.h"
#include "ARPin.h"
#include "Engine/World.h"

AARPlacer::AARPlacer()
{
    PrimaryActorTick.bCanEverTick = false;
}

AActor* AARPlacer::SpawnOnHit(const FVector2D& ScreenPosition)
{
    // 1. Луч по геометрии, которую отслеживает ARCore/ARKit.
    const TArray<FARTraceResult> Hits = UARBlueprintLibrary::LineTraceTrackedObjects(
        ScreenPosition,
        /*bTestFeaturePoints*/ false,
        /*bTestGroundPlane*/ false,
        /*bTestPlaneExtents*/ true,
        /*bTestPlaneBoundaryPolygon*/ true);

    if (Hits.Num() == 0 || !ModelClass)
    {
        return nullptr;
    }

    // 2. Поза плоскости: положение и поворот по её нормали.
    const FTransform HitTransform = Hits[0].GetLocalToWorldTransform();

    FActorSpawnParameters Params;
    Params.SpawnCollisionHandlingOverride =
        ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

    AActor* Model = GetWorld()->SpawnActor<AActor>(
        ModelClass, HitTransform.GetLocation(), HitTransform.Rotator(), Params);

    if (!Model)
    {
        return nullptr;
    }

    // 3. Пин удерживает актор на трекаемой плоскости.
    if (USceneComponent* Root = Model->GetRootComponent())
    {
        UARBlueprintLibrary::PinComponent(Root, HitTransform, Hits[0].GetTrackedGeometry());
    }

    return Model;
}
```

Функция помечена `BlueprintCallable` — из `BP_ARPawn` достаточно ноды `Spawn On Hit`.

## 8. Сборка и установка на Android

1. Поставить Android Studio; в UE 5.4+ компоненты ставит мастер **Platforms → Android → Install SDK** (Turnkey), в 5.3 — вручную.
2. Android Studio → **More Actions → SDK Manager → SDK Tools** → **Android SDK Command-Line Tools** → **Apply**; иначе Turnkey не скачает NDK и build-tools. Закрыть Studio и перезагрузить машину. Проверить **Platforms → Android**: версии SDK совпадают, кнопок Install/Repair нет.
3. **Configure Now → Accept SDK License**, Package Name, Minimum SDK 26, Target SDK 34.
4. Телефон: «Для разработчиков», «Отладка по USB»; `adb devices` → `device`; ARCore: `adb shell pm list packages | grep com.google.ar.core`.
5. Собрать **Platforms → Android (ASTC) → Package Project** в `Saved/Builds/Android_ASTC/`; первая сборка долгая.
6. Установить `adb install -r ARCharacter-Android-Shipping-arm64.apk` или **Platforms → Android → <устройство> → Launch**.
7. Запуск: разрешить камеру, Begin Scan, навести на стол, дождаться сетки, коснуться экрана. Логи: `adb logcat -s UE ARCore`.

[МЕСТО ДЛЯ СКРИНШОТА: Output Log после Package Project, папка Saved/Builds/Android_ASTC и вывод `adb devices`.]

## 9. Продвинутая часть: распознавание метки (image target)

### 9.1 Метка и её качество

Метка — контрастное изображение с обилием деталей, без симметрии и градиентов; печать на матовой бумаге, ширина 10–15 см. Проверка:

```
arcoreimg eval-img --input_image_path=marker.png
```

Оценка 0–100, порог **75**; ниже — меняют метку, а не настройки детекции. Ручная сборка базы: `arcoreimg build-db --input_image_list_path=images.txt --output_db_path=marker.imgdb` (строки вида `marker.png|15`). При упаковке APK Unreal формирует `.imgdb` из списка кандидатов сам.

### 9.2 Ассеты и конфигурация сессии

PNG метки → Texture2D → **ПКМ → Miscellaneous → Data Asset → AR Candidate Image** → `Candidate Texture`, `Friendly Name` (`RobotMarker`), `Physical Width` = 15 см. В `D_ARSessionConfig` → **Image Tracking** → **Candidate Images** добавить ассет (отдельного «AR Candidate Image Library» в UE 5.3–5.5 нет). **bEnableAutomaticCameraOverlay** включён, `Session Type` — `World`.

### 9.3 Граф и привязка модели

Подписка — компонент **ARTrackableNotify** (`UARTrackableNotifyComponent`) в `BP_ARPawn`: события **On Add/Update/Remove Tracked Image**. Список ведёт `UARTrackedImageManager`, в Blueprint события приходят через компонент.

1. **On Add Tracked Image** → `Tracking State == Tracking`.
2. **Get Detected Image → Get Friendly Name** — сравнить с `RobotMarker`.
3. **Get Local To World Transform** → **Spawn Actor from Class** (`BP_ARCharacter`).
4. **Pin Component** с `Tracked Geometry` = изображение; **On Remove Tracked Image** → скрыть актор.

При метке 15 см масштаб модели 0.3–0.5, иначе робот закрывает метку.

[МЕСТО ДЛЯ СКРИНШОТА: AR Candidate Image с текстурой метки и Physical Width 15 см; событие On Update Tracked Image в графе.]

### 9.4 Ограничения

Трекинг зависит от платформы: на ARKit стабилен, на ARCore требует собранного `.imgdb` (проверка — `adb logcat`). Если `arcoreimg` даёт высокий балл, а метка не находится, причина — блики, малый размер в кадре или сессия не перезапущена после правки `ARSessionConfig`.

## 10. Результаты и вывод

Сделано: модель подготовлена к переносу; написан `export_fbx.py`; настроен проект Handheld AR с плагинами и Android (SDK 26/34, ARM64, Vulkan + ES3.2, ASTC, Enable ARCore); описаны импорт, `BP_ARCharacter` и материалы; собран граф постановки, C++-класс `AARPlacer`, цикл сборки APK и часть с меткой.

Проверено: настройки по документации Epic для UE 5.5, имена плагинов, ассетов и узлов, команды `arcoreimg`.

Ограничения: UE и ARCore-устройство отсутствуют, поэтому сборка, трекинг и производительность не измерены, а снимки заменены описанием; не проверены детекция метки на ARCore и стабильность Vulkan на конкретном телефоне.

Вывод: конвейер Blender → FBX → Unreal → Android/ARCore воспроизводим; критичны единицы измерения и применённые трансформации, а не геометрия. Логика AR одинакова для плоскости и метки и отличается лишь источником позы.

## 11. Контрольные вопросы

**1. Зачем применять Apply All Transforms?** Чтобы поворот и масштаб «запеклись» в геометрию, а не ушли в иерархию FBX. Иначе Unreal получает меш с ненулевым Rotation (модель на боку) и неоднородным Scale, и ломаются нормали, коллизия и габариты.

**2. Почему при импорте фигурирует множитель ×100?** Blender считает в метрах, Unreal — в сантиметрах: без единиц в FBX модель выходит в 100 раз меньше. При `Apply Scalings = FBX All` коэффициент уже в заголовке, Convert Scene Unit пересчитывает сам, и множитель возвращают к 1.0 — отсюда проверка Bounds.

**3. Что делает ARCore?** Платформа AR от Google: по кадрам камеры и данным IMU строит SLAM-трек, определяет положение телефона, находит плоскости, поддерживает якоря (в Unreal — AR-пины) и трекинг изображений; Unreal получает позы и рисует сцену поверх видео.

**4. Чем трекинг по плоскости отличается от image target?** Плоскость находится по особенностям сцены, появляется где угодно, её размер и ориентация уточняются постепенно. Image target — конкретное изображение известного размера: поза и масштаб 1:1 известны сразу, но трекинг теряется при бликах и уходе из кадра.

**5. Как измерить производительность AR-приложения?** На устройстве: `stat unit` (Frame/Game/Draw/GPU), `stat fps`, `stat rhi`; запись `stat startfile` / `stat stopfile` и Session Frontend Profiler; глубже — Unreal Insights (`-trace=cpu,gpu`). Ориентиры: 30 FPS минимум, 60 FPS цель, кадр GPU ~16 мс.

## Список источников

- [Handheld AR Template Quickstart](https://dev.epicgames.com/documentation/en-us/unreal-engine/handheld-ar-template-quickstart-in-unreal-engine), UE 5.5
- [Android Development Requirements](https://dev.epicgames.com/documentation/en-us/unreal-engine/android-development-requirements-for-unreal-engine), UE 5.5
- [UARBlueprintLibrary](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/AugmentedReality/UARBlueprintLibrary), [UARTrackableNotifyComponent](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/AugmentedReality/UARTrackableNotifyComponent), UE 5.5
- [The arcoreimg tool](https://developers.google.com/ar/develop/augmented-images/arcoreimg), Google ARCore
