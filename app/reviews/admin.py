from django.contrib import admin
from .models import Review, ReviewReply, ReviewInvitation, ReviewLink, ReviewReport, ReviewVote


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["business", "author_name", "rating", "is_verified", "is_approved", "is_rejected", "created_at"]
    list_filter = ["rating", "is_verified", "is_approved", "is_rejected", "created_at"]
    search_fields = ["title", "content", "author_name", "business__name"]
    readonly_fields = ["created_at", "updated_at"]
    date_hierarchy = "created_at"
    list_per_page = 25
    raw_id_fields = ["author", "business"]

    @admin.action(description="Approve selected reviews")
    def approve_reviews(self, request, queryset):
        queryset.update(is_verified=True)

    @admin.action(description="Flag selected reviews")
    def flag_reviews(self, request, queryset):
        queryset.update(is_verified=False)

    @admin.action(description="Approve selected reviews (make public)")
    def approve_reviews_moderation(self, request, queryset):
        queryset.update(is_approved=True)

    @admin.action(description="Unapprove selected reviews (hide from public)")
    def unapprove_reviews(self, request, queryset):
        queryset.update(is_approved=False)

    actions = [approve_reviews, flag_reviews, approve_reviews_moderation, unapprove_reviews]


@admin.register(ReviewReply)
class ReviewReplyAdmin(admin.ModelAdmin):
    list_display = ["review", "user", "created_at"]


@admin.register(ReviewInvitation)
class ReviewInvitationAdmin(admin.ModelAdmin):
    list_display = ["business", "customer_email", "status", "created_at"]
    list_filter = ["status"]


@admin.register(ReviewLink)
class ReviewLinkAdmin(admin.ModelAdmin):
    list_display = ["business", "slug", "visits", "reviews_from_link"]


@admin.register(ReviewVote)
class ReviewVoteAdmin(admin.ModelAdmin):
    list_display = ["user", "review", "is_helpful", "created_at"]


@admin.register(ReviewReport)
class ReviewReportAdmin(admin.ModelAdmin):
    list_display = ["id", "review_title", "reported_by", "reason", "status", "created_at"]
    list_filter = ["status", "reason", "created_at"]
    search_fields = ["review__title", "review__content", "user__email", "details"]
    date_hierarchy = "created_at"
    list_per_page = 25
    raw_id_fields = ["user", "review"]

    @admin.display(description="Review")
    def review_title(self, obj):
        return str(obj.review)[:50]

    @admin.display(description="Reported by")
    def reported_by(self, obj):
        return obj.user.email

    @admin.action(description="Mark as reviewed")
    def mark_reviewed(self, request, queryset):
        queryset.update(status=ReviewReport.Status.REVIEWED)

    @admin.action(description="Mark as resolved")
    def mark_resolved(self, request, queryset):
        queryset.update(status=ReviewReport.Status.RESOLVED)

    @admin.action(description="Mark as dismissed")
    def mark_dismissed(self, request, queryset):
        queryset.update(status=ReviewReport.Status.DISMISSED)

    @admin.action(description="Delete reported reviews and resolve")
    def delete_reported_reviews(self, request, queryset):
        for report in queryset.select_related("review"):
            report.review.delete()
            report.status = ReviewReport.Status.RESOLVED
            report.save(update_fields=["status"])

    actions = [mark_reviewed, mark_resolved, mark_dismissed, delete_reported_reviews]
