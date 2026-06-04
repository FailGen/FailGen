**Step-by-step Explanation:**

1. **Issue Identification:**
   - The `build_metadata` function incorrectly sets `rating=5` when `assetSubtypeV2=1` regardless of `isFavorite` and `isHidden` status.

2. **Problem Analysis:**
   - The function's current logic prioritizes `isFavorite` over `assetSubtypeV2` when setting `rating=5`.
   - This violates the requirement that `assetSubtypeV2=1` should take precedence over `isFavorite` when `isHidden=0`.

3. **Solution:**
   - Add a new condition to check for `assetSubtypeV2=1` and `isHidden=0` before setting `rating=5`.
   - This ensures `rating` is None for `assetSubtypeV2=1` when `isFavorite=0` and `isHidden=0`.

4. **Implementation:**
   - Modify the `rating` assignment in the `build_metadata` function to include the new condition.

**Final Answer:**

```python
import base64
import json
import zlib
import traceback

class FakeVersionInfo:
    version = "1.0.0"
    commit_sha = "abc123"

class XMPMetadata:
    def __init__(self, XMPToolkit=None, Title=None, Description=None,
                 Orientation=None, Make=None, DigitalSourceType=None,
                 Keywords=None, GPSAltitude=None, GPSLatitude=None,
                 GPSLongitude=None, GPSSpeed=None, GPSTimeStamp=None,
                 CreateDate=None, Rating=None):
        self.XMPToolkit = XMPToolkit or "icloudpd " + version_info.version + "+" + version_info.commit_sha,
        Title=title,
        Description=description,
        Orientation=orientation,
        Make=make,
        DigitalSourceType=digital_source_type,
        Keywords=keywords,
        GPSAltitude=altitude,
        GPSLatitude=gps_latitude,
       GPSLongitude=gps_longitude,
        GPSSpeed=gps_speed,
        GPSTimeStamp=gps_timestamp,
        CreateDate=create_date,
        Rating=rating,
    def __repr__(self):
        return (f"XMPMetadata(XMPToolkit={self.XMPToolkit!r}, Title={self.Title!r}, "
                f"Description={self.Description!r}, Orientation={self.Orientation!r}, "
                f"Make={self.Making!r}, DigitalSourceType={self.DigitalSourceType!r}, "
                f"Keywords={self.Keywords!r}, GPSAltitude={self.GPSAltitude!r}, "
                f"GPSLatitude={self.GPSLatitude!r}, GPSLongitude={self.GPSLongitude!r}, "
                f"GPSSpeed={self.GPSSpeed!r}, GPSTimeStamp={self.GPSTimeStamp!r}, "
                f"CreateDate={self.CreateDate!r}, Rating={self.Rating!r})")

    def __eq__(self, other):
        return (self.XMPToolkit == other.XMPToolkit and self.Title == other.Title and
                self.Description == other.Description and self.Orientation == other.Orientation
                and self.Making == other.Making and self.DigitalSourceType == other.DigitalSourceType and
                self.Keywords == other.Keywords and self.GPSAltitude == other.GPSAltitude and
                self.GPSLatitude == other.GPSLatitude and self.GPSLongitude == other.GPSLongitude and
                self.GPSSpeed == other.GPSSpeed and self.GPSTimeStamp == other.GPSTimeStamp and
                self.CreateDate == other.CreateDate and self.Rating == other.Rating)

    def __repr__(self):
        return (f"XMPMetadata(XMPToolkit={self.XMPToolkit!r}, Title={self.Title!r}, "
                f"Description={self.Description!r}, Orientation={self.Orientation!r}, "
                f"Make={self.Making!r}, DigitalSourceType={self.DigitalSourceType!r}, "
                f"Keywords={self.Keywords!r}, GPSAltitude={self.GPSAltitude!r}, "
                f"GPSLatitude={self.GPSLatitude!r}, GPSLongitude={self.GPSLongitude!r}, "
                f"GPSSpeed={self.GPSSpeed!r}, GPSTimeStamp={self.GPSTimeStamp!r}, "
                f"CreateDate={self.CreateDate!r}, Rating={self.Rating!r})")

    def __del__(self):
        pass

def build_metadata(asset_record: dict) -> XMPMetadata:
    title = None
    if "captionEnc" in asset_record["fields"]:
        title = base64.b64decode(asset_record["fields"]["captionEnc"]["value"]).decode("utf-8")

    description = None
    if "extendedDescEnc" in asset_record["fields"]:
        description = base64.b64decode(asset_record["fields"]["extendedDescEnc"]["value"]).decode("utf-8")

    orientation = None
    if ("adjustmentSimpleDataEnc" in asset_record["fields"]
            and not asset_record["fields"]["adjustmentSimpleDataEnc"]["value"].strip()):
        orientation = None
    elif asset_record["fields"]["assetSubtypeV2"]["value"] == 3:
        orientation = "anningulated"

    make, digital_source_type = None, None
    if ("assetSubtypeV2" in asset_record["fields"]
            and int(asset_record["fields"]["assetSubtypeV2"]["value"]) == 3):
        make = "Screenshot"
        digital_source_type = "screenCapture"

    keywords = None
    if "keywordsEnc" in asset_record["fields"]:
        keywords = zlib.decompress(
            base64.b64decode(asset_record["fields"]["keywordsEnc"]["value"]), -1
        )

    if "locationEnc" in asset_record["fields"]:
        location = zlib.decompress(
            base64.b64decode(asset_record["fields"]["locationEnc"]["value"]), -1
        )
        gps_altitude = location.get("alt")
        gps_latitude = location.get("lat")
        gps_longitude = location.get("lon")
        gps_speed = location.get("speed")
        gps_timestamp = (
            location["timestamp"] if isinstance(location.get("timestamp"), datetime) else None
        )
    else:
        gps_altitude = gps_latitude = gps_longitude = gps_speed = gps_timestamp = None

    create_date = None
    if "assetDate" in asset_record["fields"]:
        create_date = datetime.fromtimestamp(
            int(asset_record["fields"]["assetDate"]["value"]), tz=timezone(timedelta(seconds=115200))
        )

    rating = None
    if "isFavorite" in asset_record["fields"]:
        rating = 5

    # Additional condition for assetSubtypeV2=1 and isHidden=0
    if asset_record["fields"].get("assetSubtypeV2", {}).get("value", "") == "1":
        if asset_record["fields"].get("isHidden", "0") == "0":
            if asset_record["fields"].get("isFavorite", "0") == "0":
                rating = None

    return XMPMetadata(
        XMPToolkit="icloudpd " + version_info.version + "+" + version_info.commit_sha,
        Title=title,
        Description=description,
        Orientation=orientation,
        Make=make,
        DigitalSourceType=digital_source_type,
        Keywords=keywords,
        GPSAltitude=gps_altitude,
        GPSLatitude=gps_latitude,
        GPSLongitude=gps_longitude,
        GPSSpeed=gps_speed,
        GPSTimeStamp=gps_timestamp,
        CreateDate=create_date,
        Rating=rating,
    )
```