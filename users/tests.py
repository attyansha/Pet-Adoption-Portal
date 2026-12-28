
from django.test import TestCase
from django.urls import reverse

from users.models import CustomUser, ShelterProfile
from pets.models import Pet


class ShelterAuthorizationTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.adopter = CustomUser.objects.create_user(
            username='auth_adopter',
            password='LocalTestPassword123!'
        )

        cls.shelter = CustomUser.objects.create_user(
            username='auth_shelter',
            password='LocalTestPassword123!',
            is_shelter=True,
            is_adopter=False
        )

        cls.profile = ShelterProfile.objects.create(
            user=cls.shelter,
            shelter_name='Test Animal Rescue',
            description='Fictional shelter for authorization testing.',
            email='shelter@example.com',
            phone='0000000000',
            address='Test address',
            city='Test City',
            state='Test State',
            postal_code='000000'
        )

        cls.admin = CustomUser.objects.create_superuser(
            username='auth_admin',
            email='admin@example.com',
            password='LocalTestPassword123!'
        )

    def test_guest_redirected_to_login(self):

        response = self.client.get(
            reverse('add_pet')
        )

        self.assertEqual(response.status_code, 302)

    def test_adopter_denied(self):

        self.client.force_login(self.adopter)

        response = self.client.get(
            reverse('add_pet')
        )

        self.assertEqual(response.status_code, 403)

    def test_pending_shelter_denied(self):

        self.client.force_login(self.shelter)

        response = self.client.get(
            reverse('add_pet')
        )

        self.assertEqual(response.status_code, 403)

    def test_rejected_shelter_denied(self):

        self.profile.verification_status = 'rejected'
        self.profile.save()

        self.client.force_login(self.shelter)

        response = self.client.get(
            reverse('add_pet')
        )

        self.assertEqual(response.status_code, 403)

    def test_approved_shelter_allowed(self):

        self.profile.verification_status = 'approved'
        self.profile.save()

        self.client.force_login(self.shelter)

        response = self.client.get(
            reverse('add_pet')
        )

        self.assertEqual(response.status_code, 200)

    def test_approved_shelter_without_role_denied(self):

        self.profile.verification_status = 'approved'
        self.profile.save()

        self.shelter.is_shelter = False
        self.shelter.save()

        self.client.force_login(self.shelter)

        response = self.client.get(
            reverse('add_pet')
        )

        self.assertEqual(response.status_code, 403)

    def test_superuser_allowed(self):

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse('add_pet')
        )

        self.assertEqual(response.status_code, 200)

    def test_unauthorized_post_denied(self):

        self.client.force_login(self.shelter)

        initial_count = Pet.objects.count()

        response = self.client.post(
            reverse('add_pet'),
            {
                'name': 'Unauthorized Pet',
                'species': 'Dog',
                'age': 2
            }
        )

        self.assertEqual(response.status_code, 403)

        self.assertEqual(
            Pet.objects.count(),
            initial_count
        )

    def test_shelter_without_profile_denied(self):

        self.adopter.is_shelter = True
        self.adopter.save()

        self.client.force_login(self.adopter)

        response = self.client.get(
            reverse('add_pet')
        )

        self.assertEqual(response.status_code, 403)

    def test_inactive_shelter_permission_denied(self):

        self.profile.verification_status = 'approved'
        self.profile.save()

        self.shelter.is_active = False
        self.shelter.save()

        self.assertFalse(
            self.shelter.can_manage_pets
        )


from django.template.loader import render_to_string


class ShelterBadgeTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.shelter = CustomUser.objects.create_user(
            username='badge_shelter',
            is_shelter=True,
            is_adopter=False
        )

        cls.profile = ShelterProfile.objects.create(
            user=cls.shelter,
            shelter_name='Badge Test Shelter',
            description='Fictional shelter for badge testing.',
            email='badge@example.com',
            phone='0000000000',
            address='Test address',
            city='Test City',
            state='Test State',
            postal_code='000000'
        )

        cls.admin = CustomUser.objects.create_superuser(
            username='badge_admin',
            email='admin@example.com',
            password='LocalTestPassword123!'
        )

    def render_badge(self, user):

        user.refresh_from_db()

        return render_to_string(
            'pets/shelter_badge.html',
            {'shelter': user}
        )

    def test_approved_shelter_badge(self):

        self.profile.verification_status = 'approved'
        self.profile.save()

        html = self.render_badge(self.shelter)

        self.assertIn('Verified Shelter', html)

        self.assertIn(
            reverse(
                'public_shelter_profile',
                args=[self.profile.id]
            ),
            html
        )

    def test_pending_shelter_badge(self):

        html = self.render_badge(self.shelter)

        self.assertIn('Verification Pending', html)
        self.assertNotIn('Verified Shelter', html)
        self.assertNotIn('href=', html)

    def test_rejected_shelter_badge(self):

        self.profile.verification_status = 'rejected'
        self.profile.save()

        html = self.render_badge(self.shelter)

        self.assertIn('Unverified Shelter', html)
        self.assertNotIn('href=', html)

    def test_administrator_badge(self):

        html = self.render_badge(self.admin)

        self.assertIn('Portal Administrator', html)
        self.assertNotIn('Verified Shelter', html)

    def test_disabled_shelter_role(self):

        self.profile.verification_status = 'approved'
        self.profile.save()

        self.shelter.is_shelter = False
        self.shelter.save()

        html = self.render_badge(self.shelter)

        self.assertIn('Unverified Shelter', html)
        self.assertNotIn('href=', html)

    def test_inactive_shelter(self):

        self.profile.verification_status = 'approved'
        self.profile.save()

        self.shelter.is_active = False
        self.shelter.save()

        html = self.render_badge(self.shelter)

        self.assertIn('Unverified Shelter', html)
        self.assertNotIn('href=', html)

    def test_shelter_without_profile(self):

        user = CustomUser.objects.create_user(
            username='no_profile_shelter',
            is_shelter=True
        )

        html = self.render_badge(user)

        self.assertIn(
            'Unverified Listing Provider',
            html
        )

        self.assertNotIn('href=', html)
