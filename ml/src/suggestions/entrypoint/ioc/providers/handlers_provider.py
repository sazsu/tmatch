from dishka import Provider, Scope, provide

from suggestions.application.operations.notifications.record_swipe import RecordSwipeHandler
from suggestions.application.operations.notifications.record_transaction import (
    RecordTransactionHandler,
)
from suggestions.application.operations.notifications.upsert_user_profile import (
    UpsertUserProfileHandler,
)
from suggestions.application.operations.queries.get_recommendations import (
    GetRecommendationsHandler,
)
from suggestions.application.ports.affinity_gateway import AffinityGateway
from suggestions.application.ports.similarity_gateway import SimilarityGateway


class AppHandlersProvider(Provider):
    @provide(scope=Scope.REQUEST, provides=GetRecommendationsHandler)
    def provide_get_recommendations_handler(
        self, similarity_gateway: SimilarityGateway, affinity_gateway: AffinityGateway
    ) -> GetRecommendationsHandler:
        return GetRecommendationsHandler(
            similarity_gateway=similarity_gateway, affinity_gateway=affinity_gateway
        )

    @provide(scope=Scope.REQUEST, provides=RecordSwipeHandler)
    def provide_record_swipe_handler(
        self, similarity_gateway: SimilarityGateway, affinity_gateway: AffinityGateway
    ) -> RecordSwipeHandler:
        return RecordSwipeHandler(
            similarity_gateway=similarity_gateway, affinity_gateway=affinity_gateway
        )

    @provide(scope=Scope.REQUEST, provides=RecordTransactionHandler)
    def provide_record_transaction_handler(
        self, similarity_gateway: SimilarityGateway
    ) -> RecordTransactionHandler:
        return RecordTransactionHandler(similarity_gateway=similarity_gateway)

    @provide(scope=Scope.REQUEST, provides=UpsertUserProfileHandler)
    def provide_upsert_user_profile_handler(
        self, similarity_gateway: SimilarityGateway
    ) -> UpsertUserProfileHandler:
        return UpsertUserProfileHandler(similarity_gateway=similarity_gateway)
