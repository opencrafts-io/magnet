"""
Portal Adapter implementation for daystar university
url: http://student.daystar.ac.ke
"""

from typing import Set
from base.adapter import BasePortalAdapter
from base.data_models import PortalFeature


class DaystarPortalAdapter(BasePortalAdapter):
    def __init__(self):
        pass
    @property
    def university_name(self) -> str:
        return "Daystar University"

    @property
    def university_domain(self) -> str:
        return "http://daystar.ac.ke"

    @property
    def supported_features(self) -> Set[PortalFeature]:
        """
        Return set of features Daystar University portal supports.
        """
        return {
            PortalFeature.SCHEDULE,
            PortalFeature.FEES,
            PortalFeature.GRADES,
            PortalFeature.TRANSCRIPT,
            PortalFeature.EXAMS,
        }

    def supports_feature(self, feature: PortalFeature) -> bool:
        """Check if this adapter supports a specific feature"""
        return feature in self.supported_features
